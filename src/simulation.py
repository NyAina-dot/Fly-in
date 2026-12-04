from .models import Drone, Zone, Connection, MoveProposal
from .parsing import MapParser
from .pathfinding import Pathfinding


class Simulation:
    def __init__(
        self,
        parser: MapParser,
        pathfinder: Pathfinding
    ) -> None:
        self.zones: dict[str, Zone] = parser.zones
        self.connections: list[Connection] = parser.connections
        self.drones: list[Drone] = []
        self.pathfinder: Pathfinding = pathfinder
        self.turn: int = 0

    def create_drones(
        self,
        nb_drones: int,
        path: list[Zone]
    ) -> list[Drone]:

        for i in range(nb_drones):
            drone_id = f"drone_{i + 1}"
            drone = Drone(drone_id, path.copy())
            self.drones.append(drone)

        return self.drones

    @property
    def all_drones_arrived(self) -> bool:
        return all(drone.has_arrived for drone in self.drones)

    @property
    def has_drones_in_transit(self) -> bool:
        for drone in self.drones:
            if drone.is_in_transit:
                return True

        return False

    def initialize(
        self,
        nb_drones: int,
        start: Zone,
        end: Zone
    ) -> None:
        path = self.pathfinder.dijkstra(start, end, self.zones)

        if path is None:
            raise ValueError(
                "No path found between start and end zones"
            )

        self.create_drones(nb_drones, path)

    def get_next_zone(self, drone: Drone) -> Zone | None:
        if drone.has_arrived or drone.is_in_transit:
            return None

        return drone.path[drone.zone_index + 1]

    def create_move_proposal(
        self, drone: Drone
    ) -> MoveProposal | None:
        if drone.has_arrived or drone.is_in_transit:
            return None

        origin = drone.current_zone
        destination = self.get_next_zone(drone)

        if origin is None or destination is None:
            return None

        connection = origin.get_connection_to(destination)

        if connection is None:
            return None

        return MoveProposal(drone, origin, destination, connection)

    def count_drones_on_connection(
        self,
        connection: Connection
    ) -> int:
        count = 0
        
        for drone in self.drones:
            if drone.current_connection == connection:
                count = count + 1
                
        return count

    def can_use_connection(
        self,
        connection: Connection,
        proposals: list[MoveProposal]
    ) -> bool:
        current_usage = self.count_drones_on_connection(connection)
        proposed_usage = 0

        for proposal in proposals:
            if proposal.connection == connection:
                proposed_usage = proposed_usage + 1

        return (
            current_usage + proposed_usage
            < connection.capacity
        )

    def count_drones_in_zone(self, zone: Zone) -> int:
        count = 0
        
        for drone in self.drones:
            if drone.current_zone == zone:
                count += 1
                
        return count

    def can_use_zone(
        self,
        zone: Zone,
        accepted_proposals: list[MoveProposal]
    ) -> bool:
        current_usage = self.count_drones_in_zone(zone)
        reserved = self.count_reserved_drones_in_zone(zone)

        arrivals = 0
        departures = 0

        for proposal in accepted_proposals:
            if proposal.destination == zone:
                arrivals += 1

            if proposal.origin == zone:
                departures += 1

        final_usage = (
            current_usage
            - departures
            + arrivals
            + reserved
        )

        return final_usage <= zone.capacity

    def can_accept_proposal(
        self,
        proposal: MoveProposal,
        accepted_proposals: list[MoveProposal]
    ) -> bool:
        proposals = accepted_proposals + [proposal]
        return (
            self.can_use_connection(
                proposal.connection,
                accepted_proposals
            )
            and self.can_use_zone(
                proposal.destination,
                proposals
            )
        )

    def select_accepted_proposals(
        self,
        proposals: list[MoveProposal]
    ) -> list[MoveProposal]:
        accepted_proposals: list[MoveProposal] = []

        ordered_proposals = sorted(
            proposals,
            key=lambda proposal: sum(
                1 for other in proposals
                if other.destination == proposal.origin
            ),
            reverse=True
        )

        for proposal in ordered_proposals:
            if self.can_accept_proposal(
                proposal,
                accepted_proposals
            ):
                accepted_proposals.append(proposal)

        return accepted_proposals

    def apply_accepted_proposals(
        self, proposals: list[MoveProposal]
    ) -> None:
        for proposal in proposals:
            proposal.drone.start_transit(proposal.connection)

    def advance_transits(self) -> None:
        for drone in self.drones:
            if drone.is_in_transit:
                drone.transit_remaining -= 1

                if drone.transit_remaining == 0:
                    drone.finish_transit()

    def count_reserved_drones_in_zone(
        self,
        zone: Zone
    ) -> int:
        count = 0

        for drone in self.drones:
            if not drone.is_in_transit:
                continue

            next_index = drone.zone_index + 1

            if next_index < len(drone.path):
                if drone.path[next_index] == zone:
                    count += 1

        return count

    def simulate_turn(self) -> None:
        if self.all_drones_arrived:
            return

        self.advance_transits()

        proposals: list[MoveProposal] = []

        for drone in self.drones:
            proposal = self.create_move_proposal(drone)

            if proposal is not None:
                proposals.append(proposal)

        accepted_proposals = self.select_accepted_proposals(
            proposals
        )

        self.apply_accepted_proposals(accepted_proposals)

        self.turn += 1

    def run_simulation(self) -> None:
        while not self.all_drones_arrived:
            self.simulate_turn()

            if (
                not self.all_drones_arrived
                and not self.has_drones_in_transit
                and self.turn > 0
            ):
                raise RuntimeError("Simulation is blocked")
