import pygame


class Display:
    def __init__(self) -> None:
        pygame.init()

        self.width = 1000
        self.height = 700
        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )
        pygame.display.set_caption("Fly-in")
        self.clock = pygame.time.Clock()

    def run(self) -> None:
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            self.screen.fill((30, 30, 30))
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
