import hy_script as hys

COURSE_SETTINGS = hys.course_settings
COLORS = COURSE_SETTINGS['colors']

# Cycle through servers in case one is completely down
SERVERS = [None, "https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]



# this is the approximate distance of a degree of latitude at the equator in yards
LAT_DEGREE_DISTANCE_EQUATOR = 120925.62
# a degree of latitude gets approximately 13.56 yards longer per degree you go north
LAT_YDS_PER_DEGREE = 13.56

# this is the approximate distance of a degree of longitude at the equator in yards
LON_DEGREE_DISTANCE_EQUATOR_YDS = 69.172 * 5280 / 3

HOLE_BBOX_BUFFER_YARDS = 50

# set the scale of our images to be 3000 pixels for the longest distance (x or y)
IMG_SIZE = 3000