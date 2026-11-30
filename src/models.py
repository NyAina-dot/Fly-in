class Zone:
    def __init__(
        self,
        name: str,
        coord: tuple[int, int],
        colour: str,
        capacity: int,
        zone_type: str = "normal",
    ):
        self.name = name
        self.coord = coord
        self.colour = colour
        self.capacity = capacity
        self.zone_type = zone_type


class Connection:
    def __init__(
        self,
        connected_zones: tuple[Zone, Zone],
        capacity: int
    ):
        self.connected_zones = connected_zones
        self.capacity = capacity
