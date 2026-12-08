from __future__ import annotations
from dataclasses import dataclass
import random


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

    def get_connection_to(
        self,
        neighbor: Zone
    ) -> Connection | None:
        for connection in self.connections:
            if neighbor in connection.connected_zones:
                return connection
        return None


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
        if not path:
            raise ValueError("Drone path cannot be empty")

        self.drone_id = drone_id
        self.path = path
        self.zone_index = 0
        self.color = tuple(
            random.randint(80, 255) for _ in range(3)
        )

        self.current_zone: Zone | None = path[0]
        self.current_connection: Connection | None = None
        self.transit_remaining = 0

    def move(self) -> None:
        raise RuntimeError(
            "Use start_transit() and finish_transit() instead"
        )

    @property
    def has_arrived(self) -> bool:
        return (
            self.current_zone is not None
            and self.zone_index == len(self.path) - 1
        )

    @property
    def is_in_transit(self) -> bool:
        return self.current_connection is not None

    def start_transit(self, connection: Connection) -> None:
        if self.is_in_transit:
            raise RuntimeError("Drone is already in transit")

        next_zone = self.path[self.zone_index + 1]

        self.current_zone = None
        self.current_connection = connection

        if next_zone.zone_type == "restricted":
            self.transit_remaining = 2
        else:
            self.transit_remaining = 1

    def finish_transit(self) -> None:
        if not self.is_in_transit:
            raise RuntimeError("Drone is not in transit")

        self.zone_index += 1
        self.current_zone = self.path[self.zone_index]
        self.current_connection = None
        self.transit_remaining = 0


@dataclass
class MoveProposal:
    drone: Drone
    origin: Zone
    destination: Zone
    connection: Connection
