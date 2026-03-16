#local libraries
import topo, osm
import utilities as utils


class Course:
    """The master controller managing the global state, API connections, and Holes."""
    def __init__(self, course_settings):
        self.name =                  course_settings.get('name', 'output')
        self.latmin =                course_settings.get('latmin')
        self.lonmin =                course_settings.get('lonmin')
        self.latmax =                course_settings.get('latmax')
        self.lonmax =                course_settings.get('lonmax')

        self.south  = self.latmin
        self.west   = self.lonmin
        self.north  = self.latmax
        self.east   = self.lonmax

        self.replace_existing =      course_settings.get('replace_existing')
        self.colors =                course_settings.get('colors')
        self.filter_width =          course_settings.get('filter_width', 50)
        self.short_factor =          course_settings.get('short_factor', 1)
        self.med_factor =            course_settings.get('med_factor', 1)
        self.include_trees =         course_settings.get('include_trees', True)
        self.in_meters =             course_settings.get('in_meters', False)
        self.include_topo =          course_settings.get('include_topo', False)
        self.topo_interval =         course_settings.get('topo_interval', 2.0)
        self.include_topo_labels =   course_settings.get('include_topo_labels', True)
        self.topo_index_every =      course_settings.get('topo_index_every', 5)
        self.green_topo_interval =   course_settings.get('green_topo_interval', 0.5)
        self.green_topo_style =      course_settings.get('green_topo_style', 'gradient')
        self.green_topo_scale_m =    course_settings.get('green_topo_scale_m', 5.0)
        self.draw_all_fairways =     course_settings.get('draw_all_fairways', False)

        assert all(self.latmin, self.lonmin, self.latmax, self.lonmax, self.replace_existing, self.colors)

        self.load_calculated_attributes()

    def generateYardageBook():
        ways = self.getOSMGolfWays()
        if not ways:
            return

        # download all course feature data once (fairways, greens, bunkers, etc.)
        # this avoids a separate API call per hole, which causes timeouts on larger courses
        print("Downloading course feature data...")
        course_result = self.getOSMGolfData()
        if course_result is None:
            print("Error: could not download course feature data. Check your coordinates or try again later.")
            return


        path_name = self.name
        output_dir = utils.prevent_path_name_collision(path_name)

        # 2. Now create the unique directory
        output_dir.mkdir(parents=True, exist_ok=True)

        # track the holes we are doing today
        file_list = []

        # for each hole in our data:
        for way in ways:
            if way.tags.get("ref") and way.tags.get("par", None):
                hole_num = way.tags.get("ref", None)
                filename = "hole_" + str(hole_num) + ".png"
                if not replace_existing and filename in file_list:
                    print("Output file exists: skipping hole")
                    continue

                hole = Hole(way, self)


        print(f"Created directory: {output_dir}")


    def load_calculated_attributes()
        # calculate distance in yards of one degree of latitude and one degree of longitude
        self.lat_degree_distance = utils.getLatDegreeDistance(self.latmin, self.latmax)
        self.lon_degree_distance = utils.getLonDegreeDistance(self.latmin, self.latmax)

        # convert to meters if needed
        if self.in_meters:
            self.lat_degree_distance = self.lat_degree_distance * 0.9144
            self.lon_degree_distance = self.lon_degree_distance * 0.9144

    def coord_string():
        ''' return coordinate string: "latmin, lonmin, latmax, lonmax" '''
        return str(self.south) + "," + str(self.west) + "," + str(self.north) + "," + str(self.east)

    # function to get the golf holes contained within a given bounding box
    def getOSMGolfWays():
        ways = osm.getOSMGolfWays(self.coord_string())
        return ways

    # function to get all golf data contained within a given bounding box (e.g. fairways, greens, sand traps, etc)
    def getOSMGolfData():
        osm_data = osm.getOSMGolfData(self.coord_string())
        return osm_data

class Hole:
    def __init__(self, way, course):
        self.course = course
        self.way = way
        self.hole_num = way.tags.get("ref", None)
        self.par = int(way.tags.get("par", None))

        self.filename = "hole_" + str(self.hole_num) + ".png"

        if not replace_existing and file_name in file_list:
            print("Output file exists: skipping hole")
            continue


        if file_name in new_file_list:
            print("Output conflict found")
            counter = 2

        self.way_nodes = way.get_nodes(resolve_missing=True)
        self.south, self.west, self.north, self.east = self.getHoleBoundingBox()
        self.img, self.x_dim, self.y_dim, self.ypp = utils.generateBlankHoleImage()

        ''' "hole_result" is now "hole_OSM_data" '''
        self.hole_OSM_data = self.getOSMGolfData()

        # convert the hole waypoints to an array for rotation
        self.way_node_array = utils.translateNodestoNP(self.way_nodes, self.SWNE_tuple(), self.xy_dim())
        self.angle = utils.getRotateAngle(self.way_node_array)


        # features:
        self.green = Green(raw_way, self, config.COLORS['greens'])

        self.green_center = self.way_nodes[-1]
        self.green_south, self.green_west, self.green_north, self.green_east = None, None, None, None

        self.sand_traps = []
        self.tee_boxes = []
        self.fairways = []
        self.water_hazards = []
        self.woods = []
        self.trees = []


    def SWNE_tuple():
        return (self.south, self.west, self.north, self.east)

    def xy_dim():
        return self.x_dim, self.y_dim

    def coord_string():
        ''' return coordinate string: "latmin, lonmin, latmax, lonmax" '''
        return str(self.south) + "," + str(self.west) + "," + str(self.north) + "," + str(self.east)

    # function to get all golf data contained within a given bounding box (e.g. fairways, greens, sand traps, etc)
    def getOSMGolfData():
        golf_data = osm.getOSMGolfData(self.coord_string())
        return golf_data

    def getHoleBoundingBox():
        ''' given the points of a golf hole on OSM, define a bounding box for that hole '''

        # get the bounding lat and lon of this particular hole
        # print('Getting bounding box for the hole: ', datetime.now().time())

        lowest_lat, lowest_lon, highest_lat, highest_lon = utils.getBoundingBoxLatLon(self.way_nodes)

        # add 50 yards in each direction to the bounding box (to include all features like sand traps, water, etc)

        lat_distance_buffer = config.HOLE_BBOX_BUFFER_YARDS * (1/self.course.lat_degree_distance)

        lon_distance_buffer = config.HOLE_BBOX_BUFFER_YARDS * (1/self.course.lon_degree_distance)

        lowest_lat = lowest_lat - lat_distance_buffer
        highest_lat = highest_lat + lat_distance_buffer

        lowest_lon = lowest_lon - lon_distance_buffer
        highest_lon = highest_lon + lon_distance_buffer

        return lowest_lat, lowest_lon, highest_lat, highest_lon

    def generateBlankHoleImage():
        ''' create a blank image of the appropriate size to use in drawing the hole '''
        lat_distance = (self.north - self.south) * self.course.lat_degree_distance
        lon_distance = (self.east - self.west) * self.course.lon_degree_distance


        # set the scale of our images to be "config.IMG_SIZE = 3000" pixels for the longest distance (x or y)
        # also define yards per pixel and pixels per yard values to use in distance calculation
        if lat_distance >= lon_distance:
            y_dim = config.IMG_SIZE
            x_dim = int((lon_distance / lat_distance) * config.IMG_SIZE)
            ypp = lat_distance / config.IMG_SIZE
        else:
            x_dim = config.IMG_SIZE
            y_dim = int((lat_distance / lon_distance) * config.IMG_SIZE)
            ypp = lon_distance / config.IMG_SIZE


        im = np.zeros((x_dim, y_dim, 3), np.uint8)

        # Fill image with background color

        im[:] = self.course.colors['rough']

        # return the image and some other information for use in measurement
        return im, x_dim, y_dim, ypp

    def load_topograpy():
        # download elevation data and generate contour arrays (if enabled)
        self.raw_contours, self.raw_tick_positions, self.raw_tick_directions, self.USGS_elev_img, self.USGS_dem = topo.get_USGS_topography(self.SWNE_tuple(), self.xy_dim(), self.course.topo_interval, self.course.include_topo_labels):

    def identifyGreen():
        ''' # given a list of coordinates that define a golf hole in OSM, find the green '''

        # if mapped correctly, the last coordinate should mark the center of the green in OSM
        # self.green_center = self.way_nodes[-1]

        # now search all the data we have for this hole, and filter to find golf greens only
        # check each one to see if it contains the center of the green for the hole we are on
        # (we have to do this because sometimes the green from another hole might be close enough
        # to the fairway to show up in our data pull)
        green_found = False
        for way in self.hole_OSM_data.ways:
            if way.tags.get("golf", None) == "green":
                # print('Identifying green center: ', datetime.now().time())
                self.green_nodes = way.get_nodes(resolve_missing=True)
                self.green_south, self.green_west, self.green_north, self.green_east = utils.getBoundingBoxLatLon(self.green_nodes)

                # checking if the center of the green for this hole is within this green
                if self.green_center.lat > self.green_south and self.green_center.lat < self.green_north and self.green_center.lon > self.green_west and self.green_center.lon < self.green_east:
                    return

        # if we couldn't find a green, return an error
        if green_found == False:
            print("Error: green could not be found")

    def green_SWNE():
        return self.green_south, self.green_west, self.green_north, self.green_east


    def categorizeWays():
        ''' # take the data dump for a given hole and categorize all the data by feature type for drawing
        '''





        # print('Categorizing ways for hole: ', datetime.now().time())

        for way in self.hole_OSM_data.ways:

            # see how each object was tagged in OSM (and do a little extra categorizing for
            # water hazards and woods)

            golf_type = way.tags.get("golf")
            natural_type = way.tags.get("natural")

            if natural_type == "water":
                golf_type = "water_hazard"

            if way.tags.get("waterway") == "riverbank":
                golf_type = "water_hazard"

            if natural_type == "wood" or way.tags.get("landuse", None) == "forest":
                golf_type = "woods"


            # find what kind of feature we have and add its numpy array to the appropriate list

            if golf_type == "bunker":
                # node_list = list(way.get_nodes(resolve_missing=True))
                # print(node_list)
                bunker = Bunker(way, self, config.COLORS['sand'])
                sand_traps.append(bunker)

            elif golf_type == "tee":
                # node_list = list(way.get_nodes(resolve_missing=True))
                # print(node_list)
                tee = TeeBox(way, self, config.COLORS['tee'])
                tee_boxes.append(tee)

            elif golf_type == "water_hazard" or golf_type == "lateral_water_hazard":
                # node_list = list(way.get_nodes(resolve_missing=True))
                # print(node_list)
                water = Water(way, self, config.COLORS['water'])
                water_hazards.append(water)

            elif golf_type == "fairway":
                # node_list = list(way.get_nodes(resolve_missing=True))
                # print(node_list)
                fairway = Fairway(way, self, config.COLORS['fairway'])
                fairways.append(fairway)
                # print("fairway found")

            elif golf_type == "woods":
                woodland = Woodland(way, self, config.COLORS['woods'])
                woods.append(woods)

            else:
                continue


        # some fairways are mapped as relations
        for relation in hole_OSM_data.relations:
            if relation.tags.get("golf", None) == "fairway":
                # the relation is a list of ways, so we need to get the nodes for the outer way
                # print(relation.members)
                for relation_way in relation.members:
                    # print(relation_way)
                    if relation_way.role == "outer":
                        way_id = int(relation_way.ref)
                        way = hole_OSM_data.get_way(way_id, resolve_missing=True)
                        fairway = Fairway(way, self, config.COLORS['fairway'])
                        fairways.append(fairway)
                        # print("fairway found")

        # the only feature we care about that would show up as a node would be a tree

        for node in hole_OSM_data.nodes:
            if node.tags.get("natural", None) == "tree":
                way = [node]
                tree = Tree(way, self, config.COLORS['tree'])
                trees.append(tree)

        # add any ocean/sea polygons derived from coastline ways
        water_hazards.extend(coastlineToPolygons(hole_OSM_data, hole_minlat, hole_minlon, hole_maxlat, hole_maxlon, x_dim, y_dim))

        # give back a list of the numpy arrays for each feature type

        return sand_traps, tee_boxes, fairways, water_hazards, woods, trees



class Feature:
    """Base class representing a physical geographic polygon on the course."""
    def __init__(self, way, hole, color):
        self.hole = hole
        self.color = color
        self.way = way
        self.nodes = None
        self.rotated_nodes = None

        # Automatically translate geographic coords to pixel coords on init
        self.nodes = utils.translateNodestoNP(self.way.nodes, self.hole.SWNE_tuple(), self.hole.xy_dim())

    def apply_rotation(self, angle, center_point):
        """Rotates the feature's numpy array."""
        theta = np.radians(-angle)
        self.rotated_nodes = rotate_2d(self.nodes, center_point, theta)

    def adjust_to_crop(self, xmin, ymin):
        """Shifts the rotated coordinates to fit within the final cropped image boundary."""
        if self.rotated_nodes is not None:
            self.rotated_nodes[:, 0] -= xmin
            self.rotated_nodes[:, 1] -= ymin

    def draw(self, image, line_thickness=-1):
        """Draws the feature polygon onto the provided OpenCV image."""
        if self.rotated_nodes is None: return
        nds = np.int32([self.rotated_nodes])
        cv2.fillPoly(image, nds, self.color)
        if line_thickness > 0:
            cv2.polylines(image, nds, True, (0,0,0), line_thickness, lineType=cv2.LINE_AA)

# Specific Feature Subclasses can override draw rules or filtering logic
class Fairway(Feature):
    pass
class Bunker(Feature):
    pass
class Water(Feature):
    pass
class Green(Feature):
    pass
class TeeBox(Feature):
    pass
class Woodland(Feature):
    pass

class Tree(Feature):
    """Trees are point features, not polygons, requiring custom drawing logic."""
    def draw(self, image):
        if self.rotated_nodes is None: return
        tree_point = np.int32([self.rotated_nodes]).tolist()[0][0]
        x, y = int(tree_point[0]), int(tree_point[1])
        cv2.circle(image, (x, y), 50, self.color, thickness=6)
        # ... [Insert original tree cross drawing math here] ...

