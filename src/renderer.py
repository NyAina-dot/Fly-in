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
                color,
                position,
                22
            )

            pygame.draw.circle(
                self.screen,
                (255, 255, 255),
                position,
                22,
                2
            )

            label = self.font.render(
                zone.name,
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                label,
                (position[0] - label.get_width() // 2,
                 position[1] + 30)
            )

    def draw_drones(
        self,
        drones: list[Drone],
        positions: dict[str, tuple[int, int]],
        turn_progress: float
    ) -> None:
        """Draw drones, including those in transit."""
        for drone in drones:
            if drone.is_in_transit:
                origin = drone.path[drone.zone_index]
                destination = drone.path[drone.zone_index + 1]

                start_x, start_y = positions[origin.name]
                end_x, end_y = positions[destination.name]

                duration = (
                    2 if destination.zone_type == "restricted" else 1
                )

                completed = duration - drone.transit_remaining
                progress = (completed + turn_progress) / duration

                x = start_x + (end_x - start_x) * progress
                y = start_y + (end_y - start_y) * progress

            elif drone.current_zone is not None:
                x, y = positions[drone.current_zone.name]

            else:
                continue

            position = (round(x), round(y))

            pygame.draw.circle(
                self.screen,
                (255, 255, 255),
                position,
                8
            )

            label = self.font.render(
                drone.drone_id,
                True,
                (255, 255, 255)
            )

            self.screen.blit(
                label,
                (position[0] + 12, position[1] - 8)
            )

    def calculate_positions(
        self,
        zones: dict[str, Zone]
    ) -> dict[str, tuple[int, int]]:
        """Convert map coordinates into screen coordinates."""
        positions = {}

        center_x = self.screen.get_width() // 2
        center_y = self.screen.get_height() // 2
        spacing = 100

        for zone in zones.values():
            x = center_x + zone.coord[0] * spacing
            y = center_y - zone.coord[1] * spacing

            positions[zone.name] = (x, y)

        return positions

    def render_map(
        self,
        zones: dict[str, Zone],
        connections: list[Connection],
        drones: list[Drone],
        turn_progress: float
    ) -> None:
        """Render the complete map."""
        self.screen.fill(self.BACKGROUND)

        positions = self.calculate_positions(zones)

        self.draw_connections(connections, positions)
        self.draw_zones(zones, positions)
        self.draw_drones(
            drones,
            positions,
            turn_progress
        )
