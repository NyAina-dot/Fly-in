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

        self.width = 8500
        self.height = 800

        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )

        self.renderer = Renderer(self.screen)
        self.simulation = simulation
        self.zones = zones
        self.connections = connections
        self.drones = drones
        pygame.display.set_caption("Fly-in Simulation")

        self.clock = pygame.time.Clock()
        self.running = True

        self.turn_interval = 1.0
        self.elapsed_time = 0.0

    def get_turn_progress(self) -> float:
        """Return the current turn animation progress."""
        return min(
            self.elapsed_time / self.turn_interval,
            1.0
        )

    def update_simulation(self, delta_time: float) -> None:
        """Advance the simulation at regular intervals."""
        if self.simulation is None:
            return

        if self.simulation.all_drones_arrived:
            return

        self.elapsed_time += delta_time

        if self.elapsed_time >= self.turn_interval:
            self.elapsed_time -= self.turn_interval
            self.simulation.simulate_turn()

    def run(self) -> None:
        """Run the graphical application."""
        while self.running:
            delta_time = self.clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.update_simulation(delta_time)

            self.renderer.render_map(
                self.zones,
                self.connections,
                self.drones,
                self.get_turn_progress()
            )

            pygame.display.flip()

        pygame.quit()
