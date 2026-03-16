import overpy
import cv2
import math, time, os, statistics
import numpy as np
from scipy.spatial import distance as dist
from datetime import datetime

# ==========================================
# UTILITIES
# ==========================================

def hex_to_bgr(hex_code):
    """Converts a hex color string to a BGR tuple for OpenCV."""
    if hex_code.startswith("#"):
        hex_code = hex_code[1:]
    r, g, b = int(hex_code[0:2], 16), int(hex_code[2:4], 16), int(hex_code[4:6], 16)
    return (b, g, r)

def rotate_2d(pts, cnt, ang):
    """Rotates an array of points around a center point by a given angle in radians."""
    return np.dot(pts-cnt, np.array([[math.cos(ang), math.sin(ang)], [-math.sin(ang), math.cos(ang)]])) + cnt

# ==========================================
# FEATURE CLASSES
# ==========================================

class Feature:
    """Base class representing a physical geographic polygon on the course."""
    def __init__(self, raw_way, hole, color):
        self.hole = hole
        self.color = color
        self.raw_way = raw_way
        self.nodes = None
        self.rotated_nodes = None

        # Automatically translate geographic coords to pixel coords on init
        self._translate_to_numpy()

    def _translate_to_numpy(self):
        """Converts OSM lat/lon nodes into an unrotated 2D numpy array based on the hole bounding box."""
        try:
            node_list = self.raw_way.nodes
        except overpy.exception.DataIncomplete:
            node_list = self.raw_way.get_nodes(resolve_missing=True)

        nds = []
        for node in node_list:
            # References the parent Hole object for dimensions
            yfactor = ((float(node.lat) - self.hole.minlat) / (self.hole.maxlat - self.hole.minlat)) * self.hole.y_dim
            xfactor = ((float(node.lon) - self.hole.minlon) / (self.hole.maxlon - self.hole.minlon)) * self.hole.x_dim
            nds.append((int(xfactor), int(yfactor)))

        nds = np.array(nds)
        # Flip x and y for OpenCV
        nds[:, [0, 1]] = nds[:, [1, 0]]
        self.nodes = nds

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
class Fairway(Feature): pass
class Bunker(Feature): pass
class WaterHazard(Feature): pass
class Green(Feature): pass
class TeeBox(Feature): pass

class Tree(Feature):
    """Trees are point features, not polygons, requiring custom drawing logic."""
    def draw(self, image):
        if self.rotated_nodes is None: return
        tree_point = np.int32([self.rotated_nodes]).tolist()[0][0]
        x, y = int(tree_point[0]), int(tree_point[1])
        cv2.circle(image, (x, y), 50, self.color, thickness=6)
        # ... [Insert original tree cross drawing math here] ...

# ==========================================
# CORE ARCHITECTURE
# ==========================================

class Hole:
    """Manages spatial logic, scaling, and rendering for a specific hole."""
    def __init__(self, way, course):
        self.course = course
        self.raw_way = way
        self.number = way.tags.get("ref", None)
        self.par = int(way.tags.get("par", 4))

        # Spatial bounds specific to this hole (with 50 yard padding)
        self.minlat, self.minlon, self.maxlat, self.maxlon = self._calculate_bounding_box()

        # Image dimensions and scaling
        self.x_dim, self.y_dim, self.ypp = self._calculate_dimensions()
        self.rotation_angle = self._calculate_rotation()

        # Feature collections
        self.features = []
        self.green = None
        self.centerline = None # the hole waypoints

    def _calculate_bounding_box(self):
        """Determines the bounding box for just this hole with 50-yard padding."""
        nodes = self.raw_way.get_nodes(resolve_missing=True)
        minlat, minlon = min(float(n.lat) for n in nodes), min(float(n.lon) for n in nodes)
        maxlat, maxlon = max(float(n.lat) for n in nodes), max(float(n.lon) for n in nodes)

        lat_pad = 50 * (1 / self.course.lat_deg_dist)
        lon_pad = 50 * (1 / self.course.lon_deg_dist)

        return minlat - lat_pad, minlon - lon_pad, maxlat + lat_pad, maxlon + lon_pad

    def _calculate_dimensions(self):
        """Determines the pixel dimensions and Yards-Per-Pixel (YPP) for the base canvas."""
        lat_dist = (self.maxlat - self.minlat) * self.course.lat_deg_dist
        lon_dist = (self.maxlon - self.minlon) * self.course.lon_deg_dist
        scale = 3000

        if lat_dist >= lon_dist:
            return int((lon_dist / lat_dist) * scale), scale, lat_dist / scale
        else:
            return scale, int((lat_dist / lon_dist) * scale), lon_dist / scale

    def _calculate_rotation(self):
        """Calculates the angle required to orient the tee at the bottom and green at the top."""
        # ... [Insert original getRotateAngle math here utilizing self.raw_way] ...
        return 0 # Placeholder for math

    def extract_features(self, osm_data):
        """Parses the global OSM data to extract features relevant to this hole's bounding box."""
        # Find the Green
        # ... [Insert original identifyGreen logic, instantiating self.green = Green(way, self, color)]

        # Find other features
        for way in osm_data.ways:
            golf_tag = way.tags.get("golf")
            nat_tag = way.tags.get("natural")

            if golf_tag == "fairway":
                self.features.append(Fairway(way, self, self.course.colors["fairways"]))
            elif golf_tag == "bunker":
                self.features.append(Bunker(way, self, self.course.colors["sand"]))
            elif golf_tag == "tee":
                self.features.append(TeeBox(way, self, self.course.colors["tee boxes"]))
            # ... [Continue for water, woods, trees] ...

    def render_hole_image(self):
        """Handles the rotation, adjustment, and OpenCV drawing for the final image."""
        print(f"Rendering Hole {self.number}...")

        # 1. Setup base image
        base_image = np.zeros((self.x_dim, self.y_dim, 3), np.uint8)
        base_image[:] = self.course.colors["rough"]

        center_point = np.array([self.x_dim // 2, self.y_dim // 2])

        # 2. Rotate all features
        for feature in self.features:
            feature.apply_rotation(self.rotation_angle, center_point)

        # 3. Filter distant features based on hole width settings
        # ... [Insert original filterArrayList logic here, acting on self.features] ...

        # 4. Calculate crop boundaries (xmin, ymin)
        # ... [Insert original bounding box logic to find tightest crop] ...
        crop_xmin, crop_ymin = 0, 0 # Placeholder

        # 5. Adjust features to cropped canvas and draw
        for feature in self.features:
            feature.adjust_to_crop(crop_xmin, crop_ymin)
            feature.draw(base_image)

        # 6. Draw overlays (Carry Distances, Approach Arcs, Topo Lines)
        # ... [Insert original drawCarryDistances and drawFarGreenDistances logic] ...

        return base_image

class Course:
    """The master controller managing the global state, API connections, and Holes."""
    def __init__(self, bbox, colors, options):
        self.bbox = bbox
        self.colors = colors
        self.options = options
        self.holes = []

        # Calculate geographic scaling
        self.lat_deg_dist, self.lon_deg_dist = self._calculate_degree_distances()

    def set_options(options_dict):
        for key, value in

    def _calculate_degree_distances(self):
        """Calculates yards per degree of lat/lon based on course latitude."""
        avg_lat = statistics.mean([self.bbox["latmin"], self.bbox["latmax"]])
        lat_yds = 120925.62 + (abs(avg_lat) * 13.56)
        lon_yds = (69.172 * 5280 / 3) * math.cos(math.radians(avg_lat))
        return lat_yds, lon_yds

    def _fetch_osm_data(self):
        """Connects to Overpass API with retries to fetch all course data."""
        op = overpy.Overpass(url="https://overpass-api.de/api/interpreter")
        coord_str = f"{self.bbox['latmin']},{self.bbox['lonmin']},{self.bbox['latmax']},{self.bbox['lonmax']}"

        query = f"(way['golf']({coord_str});way['natural'='wood']({coord_str});node['natural'='tree']({coord_str});way['landuse'='forest']({coord_str});way['natural'='water']({coord_str});relation['golf'='fairway']({coord_str}););(._;>;);out;"

        for attempt in range(3):
            try:
                return op.query(query)
            except Exception as e:
                print(f"OSM Server busy. Retrying... (Attempt {attempt+1}/3)")
                time.sleep(1)
        return None

    def generate_yardage_book(self):
        """Main execution loop."""
        print("Fetching Course Data from OSM...")
        osm_data = self._fetch_osm_data()
        if not osm_data:
            return False

        # Identify holes and build objects
        for way in osm_data.ways:
            if way.tags.get("golf") == "hole":
                hole = Hole(way, self)
                if hole.number is not None:
                    self.holes.append(hole)

        # Process directories
        os.makedirs("output", exist_ok=True)
        os.makedirs("greens", exist_ok=True)

        for hole in self.holes:
            hole.extract_features(osm_data)

            # Generate the full hole image
            hole_image = hole.render_hole_image()
            cv2.imwrite(f"output/hole_{hole.number}.png", hole_image)

            # Generate the green inset image
            # green_image = hole.render_green_image()
            # cv2.imwrite(f"greens/hole_{hole.number}.png", green_image)

        return True