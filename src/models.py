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
        self.connections: list[Connection] = []

    def add_connection(self, connection: Connection) -> None:
        self.connections.append(connection)

    def get_neighbors(self) -> list[Zone]:
        neighbors: list[Zone] = []

        for connection in self.connections:
            neighbors.append(connection.get_other_zone(self))

        return neighbors


class Connection:
    def __init__(
        self,
        connected_zones: tuple[Zone, Zone],
        capacity: int
    ) -> None:
        self.connected_zones = connected_zones
        self.capacity = capacity
 
    def get_other_zone(self, zone: Zone) -> Zone:
        if zone == self.connected_zones[0]:
            return self.connected_zones[1]
        if zone == self.connected_zones[1]:
            return self.connected_zones[0]
        raise ValueError("Zone does not belong to this connection")
