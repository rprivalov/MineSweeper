"""MineSweeper на pygame: каркас проекта."""
import pygame

VERSION = "0.1"
WINDOW_SIZE = (480, 320)
BACKGROUND = (192, 192, 192)


def main() -> None:
    """Открывает пустое окно; Esc или крестик закрывают его."""
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption(f"MineSweeper {VERSION}")
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        screen.fill(BACKGROUND)
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()
