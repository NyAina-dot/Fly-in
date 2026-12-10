import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame
from .renderer import Renderer
from .models import Zone, Connection, Drone
from .simulation import Simulation


class Display:
    """Manage the graphical display."""

    def __init__(
        self,
        zones: dict[str, Zone],
        connections: list[Connection],
        drones: list[Drone],
        simulation: Simulation
    ) -> None:
        pygame.init()
        pygame.display.set_caption("Fly-in")

        self.width = 1700
        self.height = 900

        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )

        self.renderer = Renderer(self.screen)
        self.simulation = simulation
        self.zones = zones
        self.connections = connections
        self.drones = drones

        self.renderer.reset_visual_state(self.drones)

        pygame.display.set_caption("Fly-in Simulation")

        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False

        self.turn_interval = 1.5
        self.elapsed_time = 0.0
        self.display_turn = 0

    def update_simulation(self, delta_time: float) -> None:
        """Update visual animations and advance the simulation."""
        self.renderer.update_visual_animations(
            self.drones,
            delta_time
        )

        if self.renderer.has_pending_animations():
            self.display_turn = max(
                0,
                self.simulation.turn - 1
            )
        else:
            self.display_turn = self.simulation.turn

        if self.simulation.all_drones_arrived:
            return

        self.elapsed_time += delta_time

        if self.elapsed_time >= self.turn_interval:
            self.elapsed_time -= self.turn_interval

            accepted_proposals = self.simulation.simulate_turn()

            self.renderer.enqueue_moves(
                accepted_proposals,
                self.turn_interval
            )

    def run(self) -> None:
        """Run the graphical application."""
        while self.running:
            delta_time = self.clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.paused = not self.paused

                    elif event.key == pygame.K_r:
                        self.restart_simulation()

            keys = pygame.key.get_pressed()
            speed = 25

            if keys[pygame.K_LEFT]:
                self.renderer.pan_x += speed

            if keys[pygame.K_RIGHT]:
                self.renderer.pan_x -= speed

            if keys[pygame.K_UP]:
                self.renderer.pan_y += speed

            if keys[pygame.K_DOWN]:
                self.renderer.pan_y -= speed

            if not self.paused:
                self.update_simulation(delta_time)

            self.renderer.render_map(
                self.zones,
                self.connections,
                self.drones,
                self.display_turn,
                self.paused,
            )

            pygame.display.flip()

        pygame.quit()

    def restart_simulation(self) -> None:
        """Restart the simulation from the beginning."""
        self.simulation.initialize(
            self.simulation.nb_drones,
            self.simulation.start_hub,
            self.simulation.end_hub
        )

        self.drones = self.simulation.drones

        self.renderer.reset_visual_state(self.drones)

        self.elapsed_time = 0.0
        self.paused = False
