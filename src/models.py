class Zone:
    def __init__(
        self,
        name: str,
        coord: tuple[int, int],
        color: str,
        capacity: int,
        zone_type: str = "normal",
    ) -> None:
        self.name = name
        self.coord = coord
        self.color = color
        self.capacity = capacity
        self.zone_type = zone_type


class Connection:
    def __init__(
        self,
        connected_zones: tuple[Zone, Zone],
        capacity: int
    ) -> None:
        self.connected_zones = connected_zones
        self.capacity = capacity
