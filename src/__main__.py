from .models import Zone, Connection
from .parsing import MapParser


if __name__ == "__main__":
    map_path = "maps/easy/01_linear_path.txt"
    parser = MapParser(map_path)
    map_data = parser.load_map_file()
    parser.parse_map(map_data)
