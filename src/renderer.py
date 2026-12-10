"""Draw the map, drones, and simulation HUD."""

import pygame

from .models import Zone, Connection, Drone, MoveProposal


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
        """Initialize renderer state for a Pygame surface."""
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 16)

        self.pan_x = 0
        self.pan_y = 0
        self.spacing = 125

        self.zone_wait_duration = 0.5

        self.drone_visual_zones: dict[str, str] = {}

        self.drone_move_queues: dict[
            str,
            list[tuple[str, str, float]]
        ] = {}

        self.drone_active_moves: dict[
            str,
            tuple[str, str, float, float]
        ] = {}

        self.drone_visual_wait_times: dict[str, float] = {}

    def get_color(self, color: str) -> tuple[int, int, int]:
        """Return the RGB color corresponding to a color name."""
        try:
            parsed_color = pygame.Color(color)
            return parsed_color.r, parsed_color.g, parsed_color.b
        except ValueError:
            return self.COLORS["gray"]

    def reset_visual_state(self, drones: list[Drone]) -> None:
        """Reset all visual states to the initial drone positions."""
        self.drone_visual_zones.clear()
        self.drone_move_queues.clear()
        self.drone_active_moves.clear()
        self.drone_visual_wait_times.clear()

        for drone in drones:
            self.drone_visual_zones[drone.drone_id] = (
                drone.path[0].name
            )
            self.drone_move_queues[drone.drone_id] = []

    def enqueue_moves(
        self,
        proposals: list[MoveProposal],
        turn_interval: float
    ) -> None:
        """Add accepted simulation moves to individual visual queues."""
        for proposal in proposals:
            drone_id = proposal.drone.drone_id

            duration = turn_interval

            if proposal.destination.zone_type == "restricted":
                duration *= 2

            duration -= self.zone_wait_duration

            if drone_id not in self.drone_move_queues:
                self.drone_move_queues[drone_id] = []

            self.drone_move_queues[drone_id].append(
                (
                    proposal.origin.name,
                    proposal.destination.name,
                    duration
                )
            )

    def update_visual_animations(
        self,
        drones: list[Drone],
        delta_time: float
    ) -> None:
        """Advance each drone's visual animation independently."""
        for drone in drones:
            drone_id = drone.drone_id
            remaining_time = delta_time

            if drone_id not in self.drone_visual_zones:
                self.drone_visual_zones[drone_id] = (
                    drone.path[0].name
                )
                self.drone_move_queues[drone_id] = []

            while remaining_time > 0:
                active_move = self.drone_active_moves.get(drone_id)

                if active_move is not None:
                    origin, destination, duration, elapsed = (
                        active_move
                    )

                    step = min(
                        remaining_time,
                        duration - elapsed
                    )

                    elapsed += step
                    remaining_time -= step

                    if elapsed >= duration:
                        self.drone_visual_zones[drone_id] = (
                            destination
                        )

                        self.drone_active_moves.pop(
                            drone_id,
                            None
                        )

                        self.drone_visual_wait_times[drone_id] = (
                            self.zone_wait_duration
                        )
                    else:
                        self.drone_active_moves[drone_id] = (
                            origin,
                            destination,
                            duration,
                            elapsed
                        )
                        break

                elif self.drone_visual_wait_times.get(
                    drone_id,
                    0.0
                ) > 0:
                    wait_remaining = (
                        self.drone_visual_wait_times[drone_id]
                    )

                    step = min(remaining_time, wait_remaining)

                    wait_remaining -= step
                    remaining_time -= step

                    if wait_remaining <= 0:
                        self.drone_visual_wait_times.pop(
                            drone_id,
                            None
                        )
                    else:
                        self.drone_visual_wait_times[drone_id] = (
                            wait_remaining
                        )
                        break

                else:
                    queue = self.drone_move_queues.get(
                        drone_id,
                        []
                    )

                    if not queue:
                        break

                    origin, destination, duration = queue.pop(0)

                    visual_origin = self.drone_visual_zones[
                        drone_id
                    ]

                    self.drone_active_moves[drone_id] = (
                        visual_origin,
                        destination,
                        duration,
                        0.0
                    )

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

    def interpolate_position(
        self,
        start: tuple[int, int],
        end: tuple[int, int],
        progress: float
    ) -> tuple[int, int]:
        """Calculate an interpolated position between two points."""
        progress = max(0.0, min(progress, 1.0))

        x = round(start[0] + (end[0] - start[0]) * progress)
        y = round(start[1] + (end[1] - start[1]) * progress)

        return x, y

    def draw_drones(
        self,
        drones: list[Drone],
        positions: dict[str, tuple[int, int]]
    ) -> None:
        """Draw drones using their independent visual states."""
        for drone in drones:
            drone_id = drone.drone_id

            active_move = self.drone_active_moves.get(drone_id)

            if active_move is not None:
                origin, destination, duration, elapsed = (
                    active_move
                )

                start = positions[origin]
                end = positions[destination]

                progress = elapsed / duration

                x, y = self.interpolate_position(
                    start,
                    end,
                    progress
                )
            else:
                zone_name = self.drone_visual_zones.get(
                    drone_id,
                    drone.path[0].name
                )

                x, y = positions[zone_name]

            pygame.draw.circle(
                self.screen,
                drone.color,
                (x, y),
                20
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

    def has_pending_animations(self) -> bool:
        """Check whether any visual animation is still pending."""
        return bool(
            self.drone_active_moves
            or self.drone_visual_wait_times
            or any(
                queue
                for queue in self.drone_move_queues.values()
            )
        )

    def render_map(
        self,
        zones: dict[str, Zone],
        connections: list[Connection],
        drones: list[Drone],
        turn: int,
        paused: bool
    ) -> None:
        """Render the complete simulation map."""
        self.screen.fill(self.BACKGROUND)

        positions = self.calculate_positions(zones)

        self.draw_connections(connections, positions)
        self.draw_zones(zones, positions)
        self.draw_drones(drones, positions)
        self.draw_hud(drones, turn, paused)
