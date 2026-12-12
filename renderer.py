"""Draw the map, drones, and simulation HUD."""

import pygame

from models import Zone, Connection, Drone, MoveProposal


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

    BACKGROUND = (18, 25, 39)
    CONNECTION_COLOR = (120, 120, 135)
    HUD_WIDTH = 320
    HUD_BACKGROUND = (18, 25, 39)
    HUD_CARD = (29, 39, 57)
    HUD_BORDER = (48, 62, 82)
    HUD_TEXT = (235, 241, 249)
    HUD_MUTED = (151, 166, 185)
    HUD_ACCENT = (80, 205, 170)

    def __init__(self, screen: pygame.Surface) -> None:
        """Initialize renderer state for a Pygame surface."""
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 16)
        self.hud_title_font = pygame.font.SysFont(
            "Arial",
            23,
            bold=True
        )
        self.hud_value_font = pygame.font.SysFont(
            "Arial",
            34,
            bold=True
        )
        self.hud_body_font = pygame.font.SysFont(
            "Arial",
            16,
            bold=True
        )
        self.hud_small_font = pygame.font.SysFont("Arial", 13)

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

    def _draw_hud_text(
        self,
        text: str,
        position: tuple[int, int],
        color: tuple[int, int, int],
        font: pygame.font.Font
    ) -> None:
        """Draw a HUD label using the requested font and color."""
        label = font.render(text, True, color)
        self.screen.blit(label, position)

    def draw_hud(
        self,
        drones: list[Drone],
        turn: int,
        paused: bool
    ) -> None:
        """Draw the full-height simulation panel."""
        arrived = sum(drone.has_arrived for drone in drones)
        total = len(drones)
        status = "COMPLETED" if arrived == total else (
            "PAUSED" if paused else "RUNNING"
        )
        status_color = {
            "RUNNING": (71, 151, 235),
            "PAUSED": (238, 171, 67),
            "COMPLETED": self.HUD_ACCENT,
        }[status]

        screen_width, screen_height = self.screen.get_size()
        panel_width = min(self.HUD_WIDTH, screen_width)
        panel_x = screen_width - panel_width
        x = panel_x + 24
        content_width = panel_width - 48

        pygame.draw.rect(
            self.screen,
            self.HUD_BACKGROUND,
            (panel_x, 0, panel_width, screen_height)
        )
        pygame.draw.line(
            self.screen,
            self.HUD_BORDER,
            (panel_x, 0),
            (panel_x, screen_height),
            2
        )
        pygame.draw.circle(self.screen, self.HUD_ACCENT, (x + 7, 37), 7)
        self._draw_hud_text(
            "FLY-IN", (x + 22, 23),
            self.HUD_TEXT,
            self.hud_title_font
        )
        self._draw_hud_text(
            "DRONE SIMULATION", (x, 57),
            self.HUD_MUTED,
            self.hud_small_font
        )
        pygame.draw.line(
            self.screen,
            self.HUD_BORDER,
            (x, 86),
            (x + content_width, 86)
        )

        pygame.draw.rect(
            self.screen,
            self.HUD_CARD,
            (x, 108, content_width, 76),
            border_radius=12
        )
        pygame.draw.circle(self.screen, status_color, (x + 19, 146), 5)
        self._draw_hud_text(
            "SIMULATION STATUS", (x + 32, 121),
            self.HUD_MUTED,
            self.hud_small_font
        )
        self._draw_hud_text(
            status, (x + 32, 143),
            status_color,
            self.hud_body_font
        )

        metrics_y = 200
        pygame.draw.rect(
            self.screen,
            self.HUD_CARD,
            (x, metrics_y, content_width, 112),
            border_radius=12
        )
        divider_x = x + content_width // 2
        pygame.draw.line(
            self.screen,
            self.HUD_BORDER,
            (divider_x, metrics_y + 16),
            (divider_x, metrics_y + 96)
        )
        metrics = (
            (x + 14, "CURRENT TURN", str(turn), self.hud_value_font),
            (
                divider_x + 14,
                "DRONES ARRIVED",
                f"{arrived}/{total}",
                self.hud_body_font
            ),
        )
        for metric_x, label, value, font in metrics:
            self._draw_hud_text(
                label, (metric_x, metrics_y + 15),
                self.HUD_MUTED,
                self.hud_small_font
            )
            self._draw_hud_text(
                value, (metric_x, metrics_y + 48),
                self.HUD_TEXT,
                font
            )

        progress = arrived / total if total else 0.0
        progress_y = 334
        self._draw_hud_text(
            "FLEET PROGRESS", (x, progress_y),
            self.HUD_MUTED,
            self.hud_small_font
        )
        progress_text = self.hud_small_font.render(
            f"{progress:.0%}",
            True,
            self.HUD_TEXT
        )
        self.screen.blit(
            progress_text,
            (x + content_width - progress_text.get_width(), progress_y)
        )
        progress_rect = pygame.Rect(x, progress_y + 25, content_width, 8)
        pygame.draw.rect(
            self.screen,
            self.HUD_CARD,
            progress_rect,
            border_radius=4
        )
        if progress:
            pygame.draw.rect(
                self.screen,
                self.HUD_ACCENT,
                (x, progress_rect.y, round(content_width * progress), 8),
                border_radius=4
            )

        controls_y = 409
        self._draw_hud_text(
            "CONTROLS", (x, controls_y),
            self.HUD_MUTED,
            self.hud_small_font
        )
        controls = (
            ("SPACE", "Pause / Resume"),
            ("R", "Restart"),
            ("ARROWS", "Move camera"),
            ("Q", "Quit"),
        )
        for index, (key, action) in enumerate(controls):
            row_y = controls_y + 34 + index * 43
            key_label = self.hud_small_font.render(
                key,
                True,
                self.HUD_TEXT
            )
            key_width = key_label.get_width() + 18
            key_rect = pygame.Rect(x, row_y, key_width, 28)
            pygame.draw.rect(
                self.screen,
                self.HUD_CARD,
                key_rect,
                border_radius=7
            )
            self.screen.blit(key_label, (key_rect.x + 9, row_y + 6))
            self._draw_hud_text(
                action, (key_rect.right + 10, row_y + 6),
                self.HUD_TEXT,
                self.hud_small_font
            )

        footer_y = screen_height - 45
        pygame.draw.line(
            self.screen,
            self.HUD_BORDER,
            (x, footer_y - 10),
            (x + content_width, footer_y - 10)
        )
        self._draw_hud_text(
            "LIVE VISUALIZATION", (x, footer_y),
            self.HUD_MUTED,
            self.hud_small_font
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

        graph_width = max(
            1,
            self.screen.get_width() - min(
                self.HUD_WIDTH,
                self.screen.get_width()
            )
        )
        center_x = graph_width // 2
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
        screen_width, screen_height = self.screen.get_size()
        graph_width = max(
            1,
            screen_width - min(self.HUD_WIDTH, screen_width)
        )
        previous_clip = self.screen.get_clip()
        self.screen.set_clip(
            pygame.Rect(0, 0, graph_width, screen_height)
        )
        try:
            self.draw_connections(connections, positions)
            self.draw_zones(zones, positions)
            self.draw_drones(drones, positions)
        finally:
            self.screen.set_clip(previous_clip)

        self.draw_hud(drones, turn, paused)
