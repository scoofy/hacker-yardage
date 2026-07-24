import hyformulas_2 as hyf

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
        self.rotated_way_node_array = rotateHoleArray()

        if self.course.include_topo:
            self.raw_contours, self.raw_tick_positions, self.raw_tick_directions, self.USGS_elev_img, self.USGS_dem = self.load_topograpy()
            self.rotated_tick_positions, self.rotated_tick_directions = self.rotateTickData()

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
        raw_contours, raw_tick_positions, raw_tick_directions, USGS_elev_img, USGS_dem = topo.get_USGS_topography(self.SWNE_tuple(), self.xy_dim(), self.course.topo_interval, self.course.include_topo_labels):
        return raw_contours, raw_tick_positions, raw_tick_directions, USGS_elev_img, USGS_dem

    def rotateTickData(image, positions, directions, angle):
        ''' # rotate tick positions (about image center) and direction vectors (pure rotation, no translation)
        '''
        image = self.img
        positions = self.raw_tick_positions
        directions = self.raw_tick_directions
        angle = self.angle

        if len(positions) == 0:
            return positions, directions
        theta = np.radians(-angle)
        (height, width) = image.shape[:2]
        center = np.array([width // 2, height // 2], dtype=float)
        R = np.array([[math.cos(theta), math.sin(theta)],
                      [-math.sin(theta), math.cos(theta)]])
        rot_positions = np.dot(positions - center, R) + center
        rot_directions = np.dot(directions, R)
        return rot_positions, rot_directions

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
                self.sand_traps.append(bunker)

            elif golf_type == "tee":
                # node_list = list(way.get_nodes(resolve_missing=True))
                # print(node_list)
                tee = TeeBox(way, self, config.COLORS['tee'])
                self.tee_boxes.append(tee)

            elif golf_type == "water_hazard" or golf_type == "lateral_water_hazard":
                # node_list = list(way.get_nodes(resolve_missing=True))
                # print(node_list)
                water = Water(way, self, config.COLORS['water'])
                self.water_hazards.append(water)

            elif golf_type == "fairway":
                # node_list = list(way.get_nodes(resolve_missing=True))
                # print(node_list)
                fairway = Fairway(way, self, config.COLORS['fairway'])
                self.fairways.append(fairway)
                # print("fairway found")

            elif golf_type == "woods":
                woodland = Woodland(way, self, config.COLORS['woods'])
                self.woods.append(woods)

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
                        self.fairways.append(fairway)
                        # print("fairway found")

        # the only feature we care about that would show up as a node would be a tree

        for node in hole_OSM_data.nodes:
            if node.tags.get("natural", None) == "tree":
                way = [node]
                tree = Tree(way, self, config.COLORS['tree'])
                self.trees.append(tree)

        # add any ocean/sea polygons derived from coastline ways
        self.water_hazards.extend(self.coastlineToPolygons())

    def coastlineToPolygons():
        hole_result = self.hole_OSM_data
        hole_minlat, hole_minlon, hole_maxlat, hole_maxlon = self.SWNE_tuple()
        x_dim, y_dim = self.xy_dim()
        return hyf.coastlineToPolygons(hole_result, hole_minlat, hole_minlon, hole_maxlat, hole_maxlon, x_dim, y_dim)

    def rotateHoleArray():
        ''' # rotate an array (such as a sand trap) by the appropriate angle to show
            # the hole running from bottom to top
        '''
        image = self.img
        angle = self.angle
        array = self.way_node_array

        theta = np.radians(-angle)

        (height, width) = image.shape[:2]

        ox = width // 2
        oy = height // 2

        center = np.array([ox, oy])

        return Rotate2D(array, center, theta)




    def createHoleBoundingBox():
        ''' # take a properly rotated hole from OSM and
            create a bounding box around it
        '''

        # print('Creating hole bounding box: ', datetime.now().time())

        rotated_hole_array = self.rotated_way_node_array
        ypp = self.ypp

        hole_node_list = rotated_hole_array.tolist()

        org_bb_xmin = org_bb_ymin = 6000
        org_bb_xmax = org_bb_ymax = -6000

        for node in hole_node_list:
            org_bb_xmin = min(org_bb_xmin,node[0])
            org_bb_ymin = min(org_bb_ymin,node[1])
            org_bb_xmax = max(org_bb_xmax,node[0])
            org_bb_ymax = max(org_bb_ymax,node[1])

        # add some padding in each direction to make sure we get all the features:

        # 50 yards to the left and to the right
        bb_xmin = org_bb_xmin - (50 / ypp)
        bb_xmax = org_bb_xmax + (50 / ypp)

        # 30 yards to the top (for bunkers or water that are past the green)
        bb_ymin = org_bb_ymin - (30 / ypp)

        # 10 yards to the bottom (we don't really care about features behind the tee box)
        bb_ymax = org_bb_ymax + (10 / ypp)


        # calculate the width of our hole bounding box, and if it's too wide, trim it down a bit
        x_spread = (bb_xmax - bb_xmin) * ypp

        if x_spread > 125:

            bb_xmin += ((x_spread - 125) / 2) / ypp
            bb_xmax -= ((x_spread - 125) / 2) / ypp

            bb_xmin = min(bb_xmin, (org_bb_xmin - 15/ypp))
            bb_xmax = max(bb_xmax, (org_bb_xmax + 15/ypp))

            x_spread = (bb_xmax - bb_xmin) * ypp

            # print("Hole bounding box constrained to: ", x_spread, " yards wide")


        # print("Hole bounding box: ",bb_xmin, bb_ymin, bb_xmax, bb_ymax)

        return bb_xmin, bb_ymin, bb_xmax, bb_ymax



    def filterArrayList(tee_box=0, fairway=0, filter_yards=50, small_filter=1, med_filter=1, draw_all_fairways=False):
        ''' # take a list of features and filter out anything
            that is too far from the hole we are drawing right now
        '''
        rotated_hole_array = self.rotated_way_node_array
        ypp = self.ypp
        par = self.par

        # print('Filtering features by hole: ', datetime.now().time())

        # if we've decided not to filter anything, just return the original list
        if filter_yards == None:
            return feature_list

        # take a properly rotated hole from OSM and create a bounding box around it

        bb_xmin, bb_ymin, bb_xmax, bb_ymax = self.createHoleBoundingBox()


        # get the origin point and center of the green for this hole

        hole_node_list = rotated_hole_array.tolist()

        green_center = hole_node_list[-1]
        hole_origin = hole_node_list[0]


        # get the hole midpoint as well

        if len(hole_node_list) == 2:
            midpoint = getMidpoint(green_center, hole_origin)
        else:
            midpoint = hole_node_list[1]


        # define an empty result list
        filtered_list = []

        box_width = bb_xmax - bb_xmin


        # since par 3s are pretty short, we want to handle filtering a little differently
        if par == 3:
            par4plus = 0
        else:
            par4plus = 1

        # filtering out any tee boxes that are too close to the green
        # this helps reduce drawing extra features and carry distances
        tee_box_filter = tee_box * (90/ypp + par4plus * (140/ypp))

        # optional parameters to control how features are filtered near the tee box
        small = filter_yards * small_filter #0.5
        med = filter_yards * med_filter #0.75
        # lg =  box_width - (box_width / 1.25)


        for array in feature_list:

            centroid = array.mean(axis=0)

            x = float(centroid[0])
            y = float(centroid[1])

            # filter to see whether the point is within 75 yards
            # of the tee box (near tee) or within 150 yards (short range)

            nearest_tee = ((bb_ymax - y)*ypp < 75)
            short_range = ((bb_ymax - y)*ypp < 150)
            # mid_range = ((bb_ymax - y)*ypp < 200)

            if par == 3:
                # for par 3s, don't filter anything more constrained than the initial box
                # so, ignore whether the object is close to the tee box

                nearest_tee = False
                short_range = False
                # mid_range = False


            # first step - if the center of our object is outside the hole bounding box,
            # let's filter it out.
            # when draw_all_fairways is True, fairways skip the centroid y check so that
            # shared fairways (e.g. North Berwick 1/18) that extend past the green aren't
            # dropped before the extent check below gets a chance to evaluate them.

            if x < bb_xmin or x > bb_xmax:
                continue

            if not (fairway and draw_all_fairways):
                if y > bb_ymax or y < (bb_ymin + tee_box_filter):
                    # print("Object outside bounding box filtered out")
                    continue


            # we can add another easy check for whether a fairway belongs to the
            # current hole by seeing if it has any points that go behind the tee box or
            # past the green - if it does, we'll filter it out.
            # when draw_all_fairways is True, only filter if there is no y-range overlap
            # at all, so shared fairways that extend beyond the green are still drawn.

            if fairway == 1:

                pointlist = array.tolist()
                maxpoint = minpoint = pointlist[0]

                for point in pointlist:
                    if point[1] > maxpoint[1]:
                        maxpoint = point
                    if point[1] < minpoint[1]:
                        minpoint = point

                if draw_all_fairways:
                    if maxpoint[1] < bb_ymin or minpoint[1] > bb_ymax:
                        # print("Fairway filtered out - no y-range overlap with hole")
                        continue
                else:
                    if maxpoint[1] > bb_ymax or minpoint[1] < bb_ymin:
                        # print("Fairway filtered out - points outside of bounding box")
                        continue


            # now we're getting to trickier filtering
            # we want to calculate how far away the object is from the "center line" of the hole

            if y < midpoint[1]:
                dist_to_way = distToLine(centroid,midpoint,green_center,ypp)
            else:
                dist_to_way = distToLine(centroid,midpoint,hole_origin,ypp)

            # # print("Bounding box nearest tees: x from",(bb_xmin + (30/ypp)), "to",(bb_xmax - (30/ypp)),"y from", bb_ymin, "to", bb_ymax)
            # # print("Bounding box for tee boxes nearest tees: x from",
            # (bb_xmin + (30/ypp)), "to",(bb_xmax - (30/ypp)),"y from", (bb_ymin + (tee_box * 190 / ypp)), "to", bb_ymax)

            # if constrained:

            #     if x > bb_xmin and x < bb_xmax and y > (bb_ymin + (tee_box * 190 / ypp)) and y < bb_ymax:
            #         filtered_list.append(array)
            #     else:
            #         print("Array filtered out:", centroid)

            # else:


            # now we are going to filter based on hole width - if something is too far
            # to the left or right, we'll assume it's from a different hole and filter it out.
            # (again, there is an option to filter more aggressively near the tee box)

            if nearest_tee:
                if dist_to_way < small:
                    filtered_list.append(array)
                # else:
                    # print("Array filtered out:", centroid)

            elif short_range:
                if dist_to_way < med:
                    filtered_list.append(array)
                # else:
                    # print("Array filtered out:", centroid)

            else:
                if dist_to_way < filter_yards:
                    filtered_list.append(array)
                # else:
                    # print("Array filtered out:", centroid)

            # elif mid_range:
            #     if x > (bb_xmin + lg/2) and x < (bb_xmax - lg/2) and y > (bb_ymin + tee_box_filter) and y < bb_ymax:
            #         filtered_list.append(array)
            #     else:
            #         print("Array filtered out:", centroid)

            # else:
            #     if x > bb_xmin and x < bb_xmax and y > (bb_ymin + tee_box_filter) and y < bb_ymax:
            #         filtered_list.append(array)
            #     else:
            #         print("Array filtered out:", centroid)

        return filtered_list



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
        self.rotated_nodes = rotateArray()


    def rotateArray():
        ''' # rotate an array (such as a sand trap) by the appropriate angle to show
            # the hole running from bottom to top
        '''
        image = self.hole.img
        angle = self.hole.angle
        array = self.nodes

        theta = np.radians(-angle)

        (height, width) = image.shape[:2]

        ox = width // 2
        oy = height // 2

        center = np.array([ox, oy])

        return Rotate2D(array, center, theta)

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

class Coastline(Water):
    pass