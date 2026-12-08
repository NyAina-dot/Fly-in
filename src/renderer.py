import pygame
from .models import Zone, Connection, Drone


class Renderer:
    """Render the simulation map."""

    COLORS = {
        "green": (46, 204, 113),
        "blue": (52, 152, 219),
        "red": (231, 76, 60),
        "orange": (243, 156, 18),
        "yellow": (241, 196, 15),
        "white": (255, 255, 255),
        "gray": (149, 165, 166),
    }

    BACKGROUND = (25, 25, 35)
    CONNECTION_COLOR = (120, 120, 135)

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 16)

        self.pan_x = 0
        self.pan_y = 0
        self.spacing = 125

    def get_color(self, color: str) -> tuple[int, int, int]:
        """Return the RGB color corresponding to a color name."""
        return self.COLORS.get(color.lower(), self.COLORS["gray"])

    def draw_connections(
        self,
        connections: list[Connection],
        positions: dict[str, tuple[int, int]]
    ) -> None:
        """Draw connections between zones."""
        for connection in connections:
            zone_a, zone_b = connection.connected_zones

            pygame.draw.line(
                self.screen,
                self.CONNECTION_COLOR,
                positions[zone_a.name],
                positions[zone_b.name],
                3
            )

    def draw_zones(
        self,
        zones: dict[str, Zone],
        positions: dict[str, tuple[int, int]]
    ) -> None:
        """Draw zones and their names."""
        for zone in zones.values():
            position = positions[zone.name]
            color = self.get_color(zone.color)

            pygame.draw.circle(
                self.screen,
                self.BACKGROUND,
                position,
                34
            )
            pygame.draw.circle(
                self.screen,
                color,
                position,
                34,
                4
            )

            label = self.font.render(
                zone.name,
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                label,
                (
                    position[0] - label.get_width() // 2,
                    position[1] + 30
                )
            )

            capacity_label = self.font.render(
                f"Cap: {zone.capacity}",
                True,
                (200, 200, 200)
            )

            self.screen.blit(
                capacity_label,
                (
                    position[0] - capacity_label.get_width() // 2,
                    position[1] + 48
                )
            )

    def draw_drones(
        self,
        drones: list[Drone],
        positions: dict[str, tuple[int, int]],
        turn_progress: float
    ) -> None:
        """Draw drones at their current visual positions."""
        for drone in drones:
            if drone.is_in_transit:
                current = drone.path[drone.zone_index]
                next_zone = drone.path[drone.zone_index + 1]

                start = positions[current.name]
                end = positions[next_zone.name]

                duration = (
                    2 if next_zone.zone_type == "restricted" else 1
                )

                completed = duration - drone.transit_remaining

                progress = (
                    completed + turn_progress
                ) / duration

                progress = min(progress, 1.0)

                x = round(start[0] + (end[0] - start[0]) * progress)
                y = round(start[1] + (end[1] - start[1]) * progress)

            else:
                if drone.current_zone is None:
                    continue

                x, y = positions[drone.current_zone.name]

            pygame.draw.circle(
                self.screen,
                drone.color,
                (x, y),
                16
            )

            label = self.font.render(
                drone.drone_id.replace("drone_", "D").upper(),
                True,
                (0, 0, 0)
            )

            self.screen.blit(
                label,
                label.get_rect(center=(x, y))
            )

    def draw_hud(
        self,
        drones: list[Drone],
        turn: int,
        paused: bool
    ) -> None:
        """Draw simulation information and controls."""
        arrived = sum(drone.has_arrived for drone in drones)
        total = len(drones)

        if arrived == total:
            status = "COMPLETED"
        elif paused:
            status = "PAUSED"
        else:
            status = "RUNNING"

        texts = [
            f"Turn: {turn}",
            f"Drones arrived: {arrived}/{total}",
            f"Status: {status}",
            "",
            "CONTROLS",
            "SPACE: Pause / Resume",
            "R: Restart",
            "ARROWS: Move camera",
        ]

        for index, text in enumerate(texts):
            label = self.font.render(
                text,
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                label,
                (20, 20 + index * 25)
            )

    def calculate_positions(
        self,
        zones: dict[str, Zone]
    ) -> dict[str, tuple[int, int]]:
        """Calculate screen positions for all zones."""
        if not zones:
            return {}

        coords = [zone.coord for zone in zones.values()]

        min_x = min(coord[0] for coord in coords)
        max_x = max(coord[0] for coord in coords)
        min_y = min(coord[1] for coord in coords)
        max_y = max(coord[1] for coord in coords)

        center_x = self.screen.get_width() // 2
        center_y = self.screen.get_height() // 2

        map_center_x = (min_x + max_x) / 2
        map_center_y = (min_y + max_y) / 2

        positions = {}

        for zone in zones.values():
            x = center_x + (
                zone.coord[0] - map_center_x
            ) * self.spacing

            y = center_y - (
                zone.coord[1] - map_center_y
            ) * self.spacing

            positions[zone.name] = (
                round(x + self.pan_x),
                round(y + self.pan_y)
            )

        return positions

    def render_map(
        self,
        zones: dict[str, Zone],
        connections: list[Connection],
        drones: list[Drone],
        turn_progress: float,
        turn: int,
        paused: bool
    ) -> None:
        """Render the complete simulation map."""
        self.screen.fill(self.BACKGROUND)

        positions = self.calculate_positions(zones)

        self.draw_connections(connections, positions)
        self.draw_zones(zones, positions)
        self.draw_drones(drones, positions, turn_progress)
        self.draw_hud(drones, turn, paused)
