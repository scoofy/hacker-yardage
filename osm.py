import overpy
import config

def query_OSM(query_str):
    ''' query open street map '''
    # Cycle through servers in case one is completely down

    # config.SERVERS = [None, "https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]

    for attempt in range(3):
        for url in config.SERVERS:
            try:
                op = overpy.Overpass() if url is None else overpy.Overpass(url=url)
                return op.query(query_str)
            except Exception as e:
                if attempt < 2:
                    time.sleep(1) # Wait 1 second before retrying
                else:
                    printf("OpenStreetMap servers are too busy or dropping connections. Try running this tool later.")
                    return None

# function to get the golf holes contained within a given bounding box
def getOSMGolfWays(coord_string):
    query = f'''(way['golf'='hole']("{coord_string}"););out body;>;out skel qt;'''

    result = query_OSM(query)

    if result:
        return result.ways
    else:
        print("Error: could not download golf hole data. Check your coordinates or try again later.")
        return

def getOSMGolfData(coord_string):
        query = f'''(way['golf']("{coord_string}");way['natural'='wood']("{coord_string}");node['natural'='tree']("{coord_string}");way['landuse'='forest']("{coord_string}");way['natural'='water']("{coord_string}");way['waterway'='riverbank']("{coord_string}");way['natural'='coastline']("{coord_string}");relation['golf'='fairway']("{coord_string}"););out body;>;out skel qt;'''

        # config.SERVERS = [None, "https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]

        result = self.query_OSM(query)
        return result