import config, statistics
from pathlib import Path

# convert hex to bgr format for numpy
def hexToBGR(hex):
    if hex[0] == "#":
        hex = hex[1:]

    r = int(hex[0:2], 16)
    g = int(hex[2:4], 16)
    b = int(hex[4:6], 16)

    return (b,g,r)

# calculate length of a degree of latitude at a given location
def getLatDegreeDistance(bottom_lat, top_lat):
    # find the average latitude of our course
    average_lat = statistics.mean([bottom_lat, top_lat])

    # calculate length of a degree of latitude is at this average latitude
    lat_degree_distance_yds = config.LAT_DEGREE_DISTANCE_EQUATOR + (abs(average_lat) * config.LAT_YDS_PER_DEGREE)

    return lat_degree_distance_yds

# calculate length of a degree of longitude at a given location
def getLonDegreeDistance(bottom_lat, top_lat): # length of longitude depends on latitude because the Earth is a sphere!
    # find the average latitude of our course
    average_lat = statistics.mean([bottom_lat, top_lat])

    # do some fancy trig to calculate how far a degree of longitude is at this average latitude
    radian_avg_lat = average_lat * (math.pi/180)

    lon_distance_multiplier = math.cos(radian_avg_lat)

    lon_degree_distance_yds = config.LON_DEGREE_DISTANCE_EQUATOR_YDS * lon_distance_multiplier

    return lon_degree_distance_yds

def prevent_path_name_collision(path_name):
    output_dir = Path(path_name)
    if output_dir.exists():
        for i in range(2, 101):
            new_path = Path(f"{path_name} ({i})")
            if not new_path.exists():
                output_dir = new_path
                return output_dir
        else:
            # This runs if the loop finishes WITHOUT hitting 'break'
            raise RuntimeError("Could not find a unique directory name after 100 attempts.")
    else:
        return output_dir

def getBoundingBoxLatLon(way_nodes):
    ''' given a list of coordinates, calculate the min and max longitude and latitude '''
    for node in way_nodes:
        minlat = float(min(node.lat,  100))
        maxlat = float(max(node.lat, -100))
        minlon = float(min(node.lon,  360))
        maxlon = float(max(node.lon, -360))

    return minlat, minlon, maxlat, maxlon

def translateNodestoNP(nodes, SWNE_tuple, xy_dim):
    ''' # convert a list of coordinates to a numpy array we can use for image processing '''

    # print('Converting nodes to numpy array: ', datetime.now().time())

    south, west, north, east = SWNE_tuple
    x_dim, y_dim = xy_dim

    # convert each coordinate's location within the bounding box to a pixel location
    # ex: if a coordinate is 70% of the way east and 30% of the way north in the bounding box,
    # we want that point to be 70% from the left and 30% from the bottom of our image

    nds = []
    for node in nodes:
        yfactor = ((float(node.lat) - south) / (north - south)) * y_dim
        xfactor = ((float(node.lon) - west) / (east - west)) * x_dim

        # we need to round to integers for image processing
        column = int(xfactor)
        row = int(yfactor)
        nds.append((column, row))

    # the script uses points and not image pixels, so flip the x and y

    nds = np.array(nds)
    nds[:,[0, 1]] = nds[:,[1, 0]]

    return nds

def getRotateAngle(hole_way_nodes):
    ''' # given a list of the hole coordinates, figure out how much we need to
        # rotate our image in order to display the hole running from bottom to top
    '''
    combined_list = hole_way_nodes.tolist()

    green_center = combined_list[-1]

    midpoint = combined_list[0]

    x = green_center[0]
    y = green_center[1]

    x2 = midpoint[0]
    y2 = midpoint[1]


    bigy = max(y, y2)
    smally = min(y, y2)


    numerator = bigy - smally
    denominator = math.sqrt(((x2-x)**2)+((bigy-smally)**2))

    rads = math.acos((numerator/denominator))

    angle = math.degrees(rads)

    # adjust to get the appropriate angle for our use

    if y > y2 and x > x2:
        angle = 180 - angle
        # print("green center is lower right of midpoint")
    elif y > y2 and x < x2:
        angle = 180 + angle
        # print("green center is lower left of midpoint")
    elif y < y2 and x < x2:
        angle = 360 - angle
        # print("green center is upper left of midpoint")
    else:
        # print("green center is upper right of midpoint")
        angle=angle

    # print("Angle to be rotated is:", angle)

    return angle


def rotateArrayList(image, array_list, angle):
    ''' # given a list of arrays for a certain hole, rotate each of them by a given angle '''

    new_list = []

    for array in array_list:
        rotated_array = rotateArray(image, array, angle)
        new_list.append(rotated_array)

    return new_list


