"""Coordinate drone movements and simulation turns."""

from models import Drone, Zone, Connection, MoveProposal
from parsing import MapParser
from pathfinding import Pathfinding


class Simulation:
    """Run the turn-based drone simulation."""

    def __init__(
        self,
        parser: MapParser,
        pathfinder: Pathfinding
    ) -> None:
        """Initialize simulation state from a parsed map."""
        self.zones: dict[str, Zone] = parser.zones
        self.connections: list[Connection] = parser.connections
        self.drones: list[Drone] = []
        self.pathfinder: Pathfinding = pathfinder
        self.turn: int = 0
        self.start_hub: Zone | None = parser.start_hub
        self.end_hub: Zone | None = parser.end_hub

    def create_drones(
        self,
        nb_drones: int,
        path: list[Zone]
    ) -> list[Drone]:
        """Create drones that all follow the same path."""
        return self.create_drones_from_paths(
            nb_drones,
            [path]
        )

    def create_drones_from_paths(
        self,
        nb_drones: int,
        paths: list[list[Zone]]
    ) -> list[Drone]:
        """Create drones and distribute them across available paths."""
        for i in range(nb_drones):
            drone_id = f"drone_{i + 1}"
            path = paths[i % len(paths)]
            drone = Drone(drone_id, path.copy())
            self.drones.append(drone)

        return self.drones

    @property
    def all_drones_arrived(self) -> bool:
        """Whether every drone has reached its destination."""
        return all(drone.has_arrived for drone in self.drones)

    @property
    def has_drones_in_transit(self) -> bool:
        """Whether at least one drone is on a connection."""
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
        """Reset the simulation and create drones for the selected route."""
        self.nb_drones = nb_drones
        self.start_hub = start
        self.end_hub = end
        self.drones.clear()
        self.turn = 0

        paths = self.pathfinder.dijkstra_all_paths(
            start,
            end,
            self.zones
        )

        if not paths:
            raise ValueError(
                "No path found between start and end zones"
            )

        self.create_drones_from_paths(nb_drones, paths)

    def get_next_zone(self, drone: Drone) -> Zone | None:
        """Return the next zone for a drone that can move."""
        if drone.has_arrived or drone.is_in_transit:
            return None

        return drone.path[drone.zone_index + 1]

    def create_move_proposal(
        self, drone: Drone
    ) -> MoveProposal | None:
        """Create a move proposal if the drone can enter its next zone."""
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
        """Count drones currently occupying a connection."""
        count = 0

        for drone in self.drones:
            if drone.current_connection == connection:
                count = count + 1

        return count

    def count_drones_in_zone(self, zone: Zone) -> int:
        """Count drones currently occupying a zone."""
        count = 0

        for drone in self.drones:
            if drone.current_zone == zone:
                count += 1

        return count

    def select_accepted_proposals(
        self,
        proposals: list[MoveProposal]
    ) -> list[MoveProposal]:
        """Select the largest valid subset of proposed moves."""
        filtered_proposals = self.filter_connection_conflicts(
            proposals
        )

        return self.find_best_proposals(
            filtered_proposals,
            0,
            [],
            []
        )

    def apply_accepted_proposals(
        self, proposals: list[MoveProposal]
    ) -> None:
        """Start the transits for all accepted proposals."""
        for proposal in proposals:
            proposal.drone.start_transit(proposal.connection)

    def advance_transits(self) -> list[Drone]:
        """Advance active transits and return drones that have arrived."""
        arrived_drones: list[Drone] = []

        for drone in self.drones:
            if not drone.is_in_transit:
                continue

            if not 0 <= drone.zone_index < len(drone.path) - 1:
                raise RuntimeError(
                    f"Invalid zone index for {drone.drone_id}"
                )

            if drone.current_zone is not None:
                raise RuntimeError(
                    f"Invalid current zone for {drone.drone_id}"
                )

            if drone.transit_remaining <= 0:
                raise RuntimeError(
                    f"Invalid transit state for {drone.drone_id}"
                )

            next_zone = drone.path[drone.zone_index + 1]
            expected_connection = drone.path[
                drone.zone_index
            ].get_connection_to(next_zone)

            if drone.current_connection != expected_connection:
                raise RuntimeError(
                    f"Invalid connection for {drone.drone_id}"
                )

            max_duration = (
                2 if next_zone.zone_type == "restricted" else 1
            )

            if drone.transit_remaining > max_duration:
                raise RuntimeError(
                    f"Invalid transit duration for {drone.drone_id}"
                )

            drone.transit_remaining -= 1

            if drone.transit_remaining == 0:
                drone.finish_transit()
                arrived_drones.append(drone)

        return arrived_drones

    def count_reserved_drones_in_zone(
        self,
        zone: Zone
    ) -> int:
        """Count in-transit drones that have reserved a zone."""
        count = 0

        for drone in self.drones:
            if not drone.is_in_transit:
                continue

            next_index = drone.zone_index + 1

            if next_index < len(drone.path):
                if drone.path[next_index] == zone:
                    count += 1

        return count

    def can_accept_all_proposals(
        self,
        proposals: list[MoveProposal]
    ) -> bool:
        """Check whether all proposals respect capacities."""
        for connection in {
            proposal.connection for proposal in proposals
        }:
            current_usage = self.count_drones_on_connection(
                connection
            )
            proposed_usage = sum(
                1 for proposal in proposals
                if proposal.connection == connection
            )
            if current_usage + proposed_usage > connection.capacity:
                return False

        zones_to_check = set(self.zones.values())

        for proposal in proposals:
            zones_to_check.add(proposal.origin)
            zones_to_check.add(proposal.destination)

        for zone in zones_to_check:
            if zone == self.end_hub or zone == self.start_hub:
                continue
            current_usage = self.count_drones_in_zone(zone)
            reserved = self.count_reserved_drones_in_zone(zone)
            arrivals = sum(
                1 for proposal in proposals
                if proposal.destination == zone
            )
            departures = sum(
                1 for proposal in proposals
                if proposal.origin == zone
            )
            final_usage = (
                current_usage
                - departures
                + arrivals
                + reserved
            )
            if final_usage > zone.capacity:
                return False
        return True

    def find_best_proposals(
        self,
        proposals: list[MoveProposal],
        index: int,
        accepted_proposals: list[MoveProposal],
        best_proposals: list[MoveProposal]
    ) -> list[MoveProposal]:
        """Search for the largest feasible set of move proposals."""
        remaining = len(proposals) - index
        max_possible = len(accepted_proposals) + remaining

        if max_possible <= len(best_proposals):
            return best_proposals

        if index < len(proposals):
            if not self.can_still_accept_proposals(
                proposals,
                index,
                accepted_proposals
            ):
                return best_proposals

        if index >= len(proposals):
            if (
                self.can_accept_all_proposals(accepted_proposals)
                and len(accepted_proposals) > len(best_proposals)
            ):
                return accepted_proposals.copy()
            return best_proposals

        proposal = proposals[index]

        accepted_proposals.append(proposal)
        best_proposals = self.find_best_proposals(
            proposals,
            index + 1,
            accepted_proposals,
            best_proposals
        )
        accepted_proposals.pop()

        best_proposals = self.find_best_proposals(
            proposals,
            index + 1,
            accepted_proposals,
            best_proposals
        )

        return best_proposals

    def simulate_turn(
        self,
        show_output: bool = False
    ) -> list[MoveProposal]:
        """Advance one turn and return the accepted move proposals."""
        if self.all_drones_arrived:
            return []

        self.advance_transits()

        if self.all_drones_arrived:
            return []

        proposals: list[MoveProposal] = []

        for drone in self.drones:
            proposal = self.create_move_proposal(drone)

            if proposal is not None:
                proposals.append(proposal)

        accepted_proposals = self.select_accepted_proposals(proposals)

        self.apply_accepted_proposals(accepted_proposals)

        if show_output:
            print(self.format_turn_output(accepted_proposals))

        self.turn += 1

        return accepted_proposals

    def format_turn_output(
        self,
        proposals: list[MoveProposal]
    ) -> str:
        """Format accepted moves and restricted-zone transits for one turn."""
        movements = []
        proposals_by_drone = {
            proposal.drone.drone_id: proposal
            for proposal in proposals
        }

        for drone in self.drones:
            drone_id = drone.drone_id.removeprefix("drone_")
            proposal = proposals_by_drone.get(drone.drone_id)

            if proposal is not None:
                if proposal.destination.zone_type != "restricted":
                    movements.append(
                        f"D{drone_id}-{proposal.destination.name}"
                    )
                    continue
                connection_name = (
                    f"{proposal.origin.name}-"
                    f"{proposal.destination.name}"
                )
                movements.append(f"D{drone_id}-{connection_name}")
            elif drone.is_in_transit:
                destination = drone.path[drone.zone_index + 1]
                if destination.zone_type == "restricted":
                    origin = drone.path[drone.zone_index]
                    movements.append(
                        f"D{drone_id}-{origin.name}-{destination.name}"
                    )

        return " ".join(movements)

    def group_proposals_by_connection(
        self,
        proposals: list[MoveProposal]
    ) -> dict[Connection, list[MoveProposal]]:
        """Group proposed moves by the connection they use."""
        grouped: dict[Connection, list[MoveProposal]] = {}

        for proposal in proposals:
            if proposal.connection not in grouped:
                grouped[proposal.connection] = []
            grouped[proposal.connection].append(proposal)

        return grouped

    def get_connection_conflicts(
        self,
        proposals: list[MoveProposal]
    ) -> dict[Connection, list[MoveProposal]]:
        """Return connections whose proposals exceed available capacity."""
        conflicts: dict[Connection, list[MoveProposal]] = {}

        grouped = self.group_proposals_by_connection(proposals)

        for connection, connection_proposals in grouped.items():
            available_capacity = (
                connection.capacity
                - self.count_drones_on_connection(connection)
            )

            if len(connection_proposals) > available_capacity:
                conflicts[connection] = connection_proposals

        return conflicts

    def filter_connection_conflicts(
        self,
        proposals: list[MoveProposal]
    ) -> list[MoveProposal]:
        """Remove proposals that exceed connection capacity."""
        conflicts = self.get_connection_conflicts(proposals)
        filtered: list[MoveProposal] = []
        kept_by_connection: dict[Connection, int] = {}
        available_capacities: dict[Connection, int] = {}

        for connection in conflicts:
            available_capacity = (
                connection.capacity
                - self.count_drones_on_connection(connection)
            )
            available_capacities[connection] = available_capacity
            kept_by_connection[connection] = 0

        for proposal in proposals:
            connection = proposal.connection

            if connection not in conflicts:
                filtered.append(proposal)
                continue

            if (
                kept_by_connection[connection]
                < available_capacities[connection]
            ):
                filtered.append(proposal)
                kept_by_connection[connection] += 1

        return filtered

    def can_still_accept_proposals(
        self,
        proposals: list[MoveProposal],
        index: int,
        accepted_proposals: list[MoveProposal]
    ) -> bool:
        """Check whether remaining proposals can still form a valid set."""
        for connection in {
            proposal.connection for proposal in accepted_proposals
        }:
            current_usage = self.count_drones_on_connection(connection)
            accepted_usage = sum(
                1 for proposal in accepted_proposals
                if proposal.connection == connection
            )

            if current_usage + accepted_usage > connection.capacity:
                return False

        remaining_proposals = proposals[index:]

        zones_to_check = set(self.zones.values())

        for proposal in proposals:
            zones_to_check.add(proposal.origin)
            zones_to_check.add(proposal.destination)

        for zone in zones_to_check:
            if zone == self.start_hub or zone == self.end_hub:
                continue

            current_usage = self.count_drones_in_zone(zone)
            reserved = self.count_reserved_drones_in_zone(zone)

            accepted_departures = sum(
                1 for proposal in accepted_proposals
                if proposal.origin == zone
            )
            accepted_arrivals = sum(
                1 for proposal in accepted_proposals
                if proposal.destination == zone
            )
            possible_departures = sum(
                1 for proposal in remaining_proposals
                if proposal.origin == zone
            )

            minimum_usage = (
                current_usage
                - accepted_departures
                - possible_departures
                + accepted_arrivals
                + reserved
            )

            if minimum_usage > zone.capacity:
                return False

        return True

    def run_simulation(self) -> None:
        """Run turns until all drones arrive or progress is blocked."""
        while not self.all_drones_arrived:
            had_drones_in_transit = self.has_drones_in_transit

            self.simulate_turn(show_output=True)

            if (
                not self.all_drones_arrived
                and not self.has_drones_in_transit
                and not had_drones_in_transit
                and self.turn > 0
            ):
                raise RuntimeError("Simulation is blocked")
