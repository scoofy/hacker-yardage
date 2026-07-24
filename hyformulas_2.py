
def coastlineToPolygons(hole_result, hole_minlat, hole_minlon, hole_maxlat, hole_maxlon, x_dim, y_dim):
    ''' # convert natural=coastline ways in the OSM result into filled ocean polygon arrays.
        # OSM coastline convention: land is to the LEFT of way direction, ocean to the RIGHT.
        # open chains are closed by tracing the bbox boundary clockwise (which stays on the ocean/right side).
    '''
    coastline_ways = [w for w in hole_result.ways if w.tags.get("natural") == "coastline"]
    if not coastline_ways:
        return []

    chains = _chainCoastlineWays(coastline_ways)
    polygons = []

    for chain in chains:
        if len(chain) < 2:
            continue

        # clip the chain to the bbox, collecting continuous segments
        segments = []
        current_seg = []

        for i in range(len(chain) - 1):
            clipped = _clipSegmentToBBox(chain[i], chain[i + 1],
                                         hole_minlat, hole_minlon, hole_maxlat, hole_maxlon)
            if clipped is None:
                if current_seg:
                    segments.append(current_seg)
                    current_seg = []
                continue

            c1, c2 = clipped
            if not current_seg:
                current_seg = [c1, c2]
            elif abs(current_seg[-1][0] - c1[0]) < 1e-9 and abs(current_seg[-1][1] - c1[1]) < 1e-9:
                current_seg.append(c2)
            else:
                segments.append(current_seg)
                current_seg = [c1, c2]

        if current_seg:
            segments.append(current_seg)

        for seg in segments:
            if len(seg) < 2:
                continue

            start_pt = seg[0]
            end_pt = seg[-1]

            pos_start = _clockwisePos(start_pt[0], start_pt[1], hole_minlat, hole_minlon, hole_maxlat, hole_maxlon)
            pos_end   = _clockwisePos(end_pt[0],   end_pt[1],   hole_minlat, hole_minlon, hole_maxlat, hole_maxlon)

            closing = _cornersClockwiseBetween(pos_end, pos_start, hole_minlat, hole_minlon, hole_maxlat, hole_maxlon)

            all_latlons = seg + closing

            # convert to pixel coords using the same convention as translateWaytoNP:
            # point = (yfactor, xfactor) = (lat-based, lon-based) after the axis swap
            pixel_pts = []
            for lat, lon in all_latlons:
                yfactor = int(((lat - hole_minlat) / (hole_maxlat - hole_minlat)) * y_dim)
                xfactor = int(((lon - hole_minlon) / (hole_maxlon - hole_minlon)) * x_dim)
                pixel_pts.append((yfactor, xfactor))

            polygons.append(np.array(pixel_pts))

    return polygons


def _chainCoastlineWays(coastline_ways):
    ''' # chain OSM coastline ways into ordered lat/lon paths by matching endpoint node IDs '''

    way_data = []
    for way in coastline_ways:
        try:
            nodes = way.nodes
        except overpy.exception.DataIncomplete:
            nodes = way.get_nodes(resolve_missing=True)
        latlons = [(float(n.lat), float(n.lon)) for n in nodes]
        way_data.append({'latlons': latlons, 'start_id': nodes[0].id, 'end_id': nodes[-1].id, 'used': False})

    # build lookup: start_node_id -> way index (coastlines are directed, so only chain forward)
    node_starts = {wd['start_id']: i for i, wd in enumerate(way_data)}

    chains = []
    for start_idx in range(len(way_data)):
        wd = way_data[start_idx]
        if wd['used']:
            continue
        wd['used'] = True
        chain = list(wd['latlons'])
        current_end_id = wd['end_id']

        while current_end_id in node_starts:
            next_idx = node_starts[current_end_id]
            next_wd = way_data[next_idx]
            if next_wd['used']:
                break
            next_wd['used'] = True
            chain.extend(next_wd['latlons'][1:])  # skip duplicate connecting node
            current_end_id = next_wd['end_id']

        chains.append(chain)

    return chains


def _clipSegmentToBBox(p1, p2, minlat, minlon, maxlat, maxlon):
    ''' # clip a lat/lon segment to a bounding box using Liang-Barsky; returns clipped endpoints or None '''

    lat1, lon1 = p1
    lat2, lon2 = p2
    dlat, dlon = lat2 - lat1, lon2 - lon1
    t0, t1 = 0.0, 1.0

    for p, q in [(-dlat, lat1 - minlat), (dlat, maxlat - lat1),
                 (-dlon, lon1 - minlon), (dlon, maxlon - lon1)]:
        if p == 0:
            if q < 0:
                return None
        elif p < 0:
            t0 = max(t0, q / p)
        else:
            t1 = min(t1, q / p)

    if t0 > t1:
        return None

    return (lat1 + t0 * dlat, lon1 + t0 * dlon), (lat1 + t1 * dlat, lon1 + t1 * dlon)



def _clockwisePos(lat, lon, minlat, minlon, maxlat, maxlon):
    ''' # return the clockwise position (0-4) of a lat/lon point on the bbox boundary
        # 0 = NE corner, 0-1 = east edge going south, 1 = SE, 1-2 = south edge going west,
        # 2 = SW, 2-3 = west edge going north, 3 = NW, 3-4 = north edge going east
    '''

    lat_r = maxlat - minlat
    lon_r = maxlon - minlon

    d_east  = abs(lon - maxlon)
    d_south = abs(lat - minlat)
    d_west  = abs(lon - minlon)
    d_north = abs(lat - maxlat)

    nearest = min(d_east, d_south, d_west, d_north)

    if nearest == d_east:
        return (maxlat - lat) / lat_r          # 0 .. 1
    elif nearest == d_south:
        return 1 + (maxlon - lon) / lon_r      # 1 .. 2
    elif nearest == d_west:
        return 2 + (lat - minlat) / lat_r      # 2 .. 3
    else:
        return 3 + (lon - minlon) / lon_r      # 3 .. 4


def _cornersClockwiseBetween(pos_end, pos_start, minlat, minlon, maxlat, maxlon):
    ''' # given two clockwise positions on the bbox boundary, return the bbox corner lat/lon points
        # that fall between pos_end and pos_start going clockwise (i.e., increasing pos mod 4)
    '''

    # corners and their clockwise positions: SE=1, SW=2, NW=3, NE=4(=0)
    all_corners = [
        (1.0, (minlat, maxlon)),  # SE
        (2.0, (minlat, minlon)),  # SW
        (3.0, (maxlat, minlon)),  # NW
        (4.0, (maxlat, maxlon)),  # NE
    ]

    result = []
    arc_len = (pos_start - pos_end) % 4
    if arc_len == 0:
        return []

    for corner_pos, corner_latlon in all_corners:
        dist_from_end = (corner_pos - pos_end) % 4
        if 0 < dist_from_end < arc_len:
            result.append((dist_from_end, corner_latlon))

    result.sort(key=lambda x: x[0])
    return [r[1] for r in result]