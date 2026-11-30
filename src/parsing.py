from .models import Zone, Connection


class MapParser:
    def __init__(
        self,
        file_path: str,
        zones: list[Zone]
    ):
        self.file_path = file_path
        self.zones = zones

    def load_map_file(self):
        with open(self.file_path, "r", encoding="utf-8") as file:
            data = file.read()
