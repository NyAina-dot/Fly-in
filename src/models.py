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


class Drone:
    def __init__(
        self,
        drone_id: str,
        path: list[Zone]
    ) -> None:
        self.drone_id = drone_id
        self.path = path
        self.zone_index = 0

        if not path:
            raise ValueError("Drone path cannot be empty")

    @property
    def current_zone(self) -> Zone:
        return self.path[self.zone_index]

    def move(self) -> None:
        if not self.has_arrived:
            self.zone_index += 1

    @property
    def has_arrived(self) -> bool:
        return self.zone_index == len(self.path) - 1
