"""Manage the graphical simulation display."""

import pygame
from renderer import Renderer
from models import Zone, Connection, Drone
from simulation import Simulation


class Display:
    """Manage the graphical display."""

    def __init__(
        self,
        zones: dict[str, Zone],
        connections: list[Connection],
        drones: list[Drone],
        simulation: Simulation
    ) -> None:
        """Initialize the window and simulation display state."""
        pygame.init()
        pygame.display.set_caption("Fly-in")

        self.width = 1700
        self.height = 800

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

    def update_simulation(self, delta_time: float) -> None:
        """Update visual animations and advance the simulation."""
        self.renderer.update_visual_animations(
            self.drones,
            delta_time
        )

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

                    elif event.key == pygame.K_q:
                        self.running = False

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
                self.simulation.turn,
                self.paused,
            )

            pygame.display.flip()

        pygame.quit()

    def restart_simulation(self) -> None:
        """Restart the simulation from the beginning."""
        start_hub = self.simulation.start_hub
        end_hub = self.simulation.end_hub

        if start_hub is None or end_hub is None:
            raise RuntimeError("Simulation hubs are not initialized")

        self.simulation.initialize(
            self.simulation.nb_drones,
            start_hub,
            end_hub
        )

        self.drones = self.simulation.drones

        self.renderer.reset_visual_state(self.drones)

        self.elapsed_time = 0.0
        self.paused = False
