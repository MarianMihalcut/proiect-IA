import pygame

from controller.game_controller import GameController

FPS = 60


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Connect Four: om vs AI")
    controller = GameController(screen)
    clock = pygame.time.Clock()
    running = True
    while running:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False
            else:
                controller.handle_event(event)
        controller.update(dt)
        controller.view.draw()
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
