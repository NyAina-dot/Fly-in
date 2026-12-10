from .models import Zone


class Pathfinding:
    def get_lowest_distance_zone(
        self,
        distances: dict[str, int | float],
        visited: set[str]
    ) -> str | None:
        min_distance = float("inf")
        lowest_zone: str | None = None

        for zone, distance in distances.items():
            if zone not in visited and distance < min_distance:
                min_distance = distance
                lowest_zone = zone

        return lowest_zone

    def get_movement_cost(self, zone: Zone) -> float | None:
        if zone.zone_type == "blocked":
            return None
        if zone.zone_type == "restricted":
            return 2.0
        if zone.zone_type == "priority":
            return 0.5
        if zone.zone_type == "normal":
            return 1.0
        raise ValueError(f"Unknown zone type: {zone.zone_type}")

    def dijkstra(
        self,
        start: Zone,
        end: Zone,
        zones: dict[str, Zone]
    ) -> list[Zone] | None:
        distances: dict[str, int | float] = {}
        previous_zones: dict[str, str | list[str]] = {}
        visited: set[str] = set()

        for zone in zones.values():
            distances[zone.name] = float("inf")
            previous_zones[zone.name] = []

        distances[start.name] = 0

        while True:
            current_zone_name = self.get_lowest_distance_zone(distances, visited)

            if current_zone_name is None:
                break

            if current_zone_name == end.name:
                break

            visited.add(current_zone_name)
            current_zone = zones[current_zone_name]

            for neighbor in current_zone.get_neighbors():
                if neighbor.name in visited:
                    continue

                cost = self.get_movement_cost(neighbor)

                if cost is None:
                    continue

                new_distance = distances[current_zone_name] + cost

                if new_distance < distances[neighbor.name]:
                    distances[neighbor.name] = new_distance
                    previous_zones[neighbor.name] = [current_zone_name]

                elif new_distance == distances[neighbor.name]:
                    previous_zones[neighbor.name].append(current_zone_name)

        if distances[end.name] == float("inf"):
            return None

        return self.reconstruct_paths(end, previous_zones, zones)

    def dijkstra_all_paths(
        self,
        start: Zone,
        end: Zone,
        zones: dict[str, Zone]
    ) -> list[list[Zone]]:
        distances: dict[str, int | float] = {}
        previous_zones: dict[str, list[str]] = {}
        visited: set[str] = set()

        for zone in zones.values():
            distances[zone.name] = float("inf")
            previous_zones[zone.name] = []

        distances[start.name] = 0

        while True:
            current_zone_name = self.get_lowest_distance_zone(
                distances,
                visited
            )

            if current_zone_name is None:
                break

            if distances[current_zone_name] > distances[end.name]:
                break

            visited.add(current_zone_name)
            current_zone = zones[current_zone_name]

            for neighbor in current_zone.get_neighbors():
                if neighbor.name in visited:
                    continue

                cost = self.get_movement_cost(neighbor)

                if cost is None:
                    continue

                new_distance = distances[current_zone_name] + cost

                if new_distance < distances[neighbor.name]:
                    distances[neighbor.name] = new_distance
                    previous_zones[neighbor.name] = [current_zone_name]

                elif new_distance == distances[neighbor.name]:
                    previous_zones[neighbor.name].append(current_zone_name)

        if distances[end.name] == float("inf"):
            return []

        return self.reconstruct_paths(
            start,
            end,
            previous_zones,
            zones
        )

    def reconstruct_paths(
        self,
        start: Zone,
        end: Zone,
        previous_zones: dict[str, list[str]],
        zones: dict[str, Zone]
    ) -> list[list[Zone]]:
        paths: list[list[Zone]] = []

        def build_paths(
            current: str,
            path: list[str]
        ) -> None:
            if current == start.name:
                complete_path = [zones[name] for name in reversed(path)]
                paths.append(complete_path)
                return

            for previous in previous_zones[current]:
                build_paths(previous, path + [previous])

        build_paths(end.name, [end.name])
        return paths
