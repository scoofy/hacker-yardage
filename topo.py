def get_USGS_topography(SWNE_tuple, xy_dim, topo_interval, include_topo_labels):
    # download elevation data and generate contour arrays (if enabled)
    x_dim, y_dim = xy_dim

    # items to return
    raw_contours = []
    raw_tick_positions = np.zeros((0, 2), dtype=float)
    raw_tick_directions = np.zeros((0, 2), dtype=float)
    USGS_elev_img = None
    USGS_dem = None
    ###

    USGS_dem = getUSGSDigitalElevationModel(SWNE_tuple)
    if USGS_dem is not None:
        print(f"  Topo: DEM downloaded — shape {USGS_dem.shape}, CRS {USGS_dem.rio.crs}")
        USGS_elev_img = demToElevationImage(USGS_dem, SWNE_tuple, self.x_dim, self.y_dim)
        print(f"  Topo: elevation image {USGS_elev_img.shape}, values {USGS_elev_img.min():.1f}m – {USGS_elev_img.max():.1f}m")
        raw_contours = getContourArrays(USGS_elev_img, interval_m = topo_interval)

        if include_topo_labels and raw_contours:
            raw_tick_positions, raw_tick_directions = getContourTicks(raw_contours, USGS_elev_img)

    return raw_contours, raw_tick_positions, raw_tick_directions, USGS_elev_img, USGS_dem


def getUSGSDigitalElevationModel(SWNE_tuple, resolution=1):
    ''' returns Digital Elevation Model (DEM) '''

    ''' download elevation data from USGS 3DEP for a bounding box using py3dep
        returns an xarray DataArray in EPSG:4326 (lat/lon), or None if unavailable
    '''
    try:
        import py3dep
    except Exception as e:
        print(f"Elevation data unavailable (topography lines will be skipped): {e}")
        return None

    south, west, north, east = SWNE_tuple

    # bounding box format for py3dep is (west, south, east, north)
    # crs=4326 tells py3dep our input bbox is in lat/lon; output is EPSG:5070 by default
    dem = py3dep.get_dem((south, west, north, east), resolution=resolution, crs=4326)
    # reproject to EPSG:4326 so dem.x/dem.y are lon/lat and demToElevationImage can use them
    dem = dem.rio.reproject("EPSG:4326")
    return dem

def demToElevationImage(dem, SWNE_tuple, x_dim, y_dim):
    ''' # resample a py3dep DEM (xarray DataArray in EPSG:4326) onto our image pixel grid
        # returns a (x_dim, y_dim) float32 numpy array where elev_img[r, c] = elevation in meters
        # image row r maps to longitude, column c maps to latitude (matching translateWaytoNP convention)
    '''
    hole_minlat, hole_minlon, hole_maxlat, hole_maxlon = SWNE_tuple

    # remove band dimension if present
    dem = dem.squeeze()

    lon_vals = dem.x.values.copy()
    lat_vals = dem.y.values.copy()
    elev_vals = dem.values.copy().astype(np.float32)

    # handle 3D arrays (e.g. remaining band dim)
    if elev_vals.ndim == 3:
        elev_vals = elev_vals[0]

    # ensure ascending order for RegularGridInterpolator
    if lat_vals[0] > lat_vals[-1]:
        lat_vals = lat_vals[::-1]
        elev_vals = elev_vals[::-1, :]

    if lon_vals[0] > lon_vals[-1]:
        lon_vals = lon_vals[::-1]
        elev_vals = elev_vals[:, ::-1]

    # fill NaN values with mean elevation so interpolation doesn't break
    nan_mask = np.isnan(elev_vals)
    if nan_mask.all():
        return np.zeros((x_dim, y_dim), dtype=np.float32)
    if nan_mask.any():
        elev_vals[nan_mask] = np.nanmean(elev_vals)

    # build interpolator: query (lat, lon) → elevation
    interpolator = RegularGridInterpolator(
        (lat_vals, lon_vals), elev_vals,
        method='linear', bounds_error=False, fill_value=None
    )

    # build target grid: for each image pixel (r, c), compute its (lat, lon)
    # row r → longitude, col c → latitude (see translateWaytoNP)
    lon_for_row = hole_minlon + (np.arange(x_dim) / x_dim) * (hole_maxlon - hole_minlon)
    lat_for_col = hole_minlat + (np.arange(y_dim) / y_dim) * (hole_maxlat - hole_minlat)

    lon_grid, lat_grid = np.meshgrid(lon_for_row, lat_for_col, indexing='ij')
    # shape: (x_dim, y_dim) — lon_grid[r, c] = lon, lat_grid[r, c] = lat

    points = np.stack([lat_grid.ravel(), lon_grid.ravel()], axis=-1)
    elev_flat = interpolator(points)
    elev_img = elev_flat.reshape(x_dim, y_dim).astype(np.float32)

    return elev_img

def getContourArrays(elev_img, interval_m):
    ''' # given an elevation image (x_dim, y_dim float32 array), generate contour line arrays
        # at the given interval (in meters). returns a list of (N, 2) float arrays, each
        # representing one contour polyline in the same pixel coordinate convention as other
        # feature arrays (cv2 (col, row) = (lat-based, lon-based) matches post-swap convention)
    '''
    # smooth the elevation to reduce jagged/noisy contours
    smoothed = cv2.GaussianBlur(elev_img, (0, 0), sigmaX=3.0, sigmaY=3.0)

    min_elev = float(np.nanmin(smoothed))
    max_elev = float(np.nanmax(smoothed))

    print(f"  Topo: elevation range {min_elev:.1f}m – {max_elev:.1f}m (delta {max_elev - min_elev:.1f}m)")

    if np.isnan(min_elev) or np.isnan(max_elev) or (max_elev - min_elev) < interval_m:
        print(f"  Topo: elevation delta is less than interval ({interval_m}m) — no contours generated")
        return []

    first_level = math.ceil(min_elev / interval_m) * interval_m
    levels = np.arange(first_level, max_elev + interval_m, interval_m)
    print(f"  Topo: {len(levels)} contour levels from {first_level:.1f}m to {levels[-1]:.1f}m at {interval_m}m interval")

    contour_arrays = []
    total_found = 0

    for level in levels:
        mask = (smoothed >= level).astype(np.uint8) * 255
        contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_TC89_L1)

        for contour in contours:
            total_found += 1
            # cv2 returns (N, 1, 2) with (x, y) = (col, row)
            # in our transposed image: col = lat-based, row = lon-based
            # this already matches the post-swap convention used by all other feature arrays
            pts = contour.reshape(-1, 2).astype(float)
            if len(pts) < 10:
                continue
            if cv2.contourArea(contour) < 100:
                continue
            contour_arrays.append(pts)

    print(f"  Topo: {len(contour_arrays)} contour lines kept (of {total_found} total found, filtered by size)")
    return contour_arrays

def getContourTicks(contour_arrays, elev_img, tick_spacing=50):
    ''' # for each contour, compute tick positions (every tick_spacing points along the line) and
        # uphill unit vectors by sampling the elevation image perpendicular to the contour.
        # elev_img is (x_dim, y_dim) with elev_img[row, col] = elevation.
        # contour points are (col, row) = (x, y), matching the post-swap convention.
        # returns (positions, directions) as (N,2) float arrays.
    '''
    x_dim, y_dim = elev_img.shape
    all_positions = []
    all_directions = []

    for pts in contour_arrays:
        n = len(pts)
        for i in range(0, n, tick_spacing):
            p = pts[i]
            j = min(i + 3, n - 1)
            dx = float(pts[j, 0] - p[0])
            dy = float(pts[j, 1] - p[1])
            length = math.sqrt(dx * dx + dy * dy)
            if length < 0.5:
                continue

            # perpendicular unit vector (two options: (px,py) and (-px,-py))
            px, py = -dy / length, dx / length
            x0, y0 = float(p[0]), float(p[1])

            # sample elevation 4 pixels away in each perpendicular direction
            xi1 = int(np.clip(x0 + px * 4, 0, y_dim - 1))
            yi1 = int(np.clip(y0 + py * 4, 0, x_dim - 1))
            xi2 = int(np.clip(x0 - px * 4, 0, y_dim - 1))
            yi2 = int(np.clip(y0 - py * 4, 0, x_dim - 1))

            if elev_img[yi1, xi1] >= elev_img[yi2, xi2]:
                uphill = np.array([px, py])
            else:
                uphill = np.array([-px, -py])

            all_positions.append(p.copy())
            all_directions.append(uphill)

    if not all_positions:
        return np.zeros((0, 2), dtype=float), np.zeros((0, 2), dtype=float)
    return np.array(all_positions, dtype=float), np.array(all_directions, dtype=float)
