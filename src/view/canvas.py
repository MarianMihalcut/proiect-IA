import pygame

from view.theme import HEIGHT, WIDTH


class Canvas:
    """Desenează pe ecran folosind coordonatele de proiectare (1920x1080)."""

    def __init__(self, surface):
        self.surface = surface
        width, height = surface.get_size()
        self.scale = min(width / WIDTH, height / HEIGHT)
        # Centrăm conținutul dacă ecranul are alte proporții
        self.offset = ((width - WIDTH * self.scale) / 2, (height - HEIGHT * self.scale) / 2)
        self.fonts = {}
        self.discs = {}

    def size(self, value) -> int:
        return max(1, round(value * self.scale))

    def to_screen(self, pos) -> tuple[int, int]:
        return tuple(round(p * self.scale + o) for p, o in zip(pos, self.offset))

    def from_screen(self, pos) -> tuple[float, float]:
        return tuple((p - o) / self.scale for p, o in zip(pos, self.offset))

    def rect(self, rect, color, border=0, radius=0) -> None:
        x, y = self.to_screen(rect[:2])
        right, bottom = self.to_screen((rect[0] + rect[2], rect[1] + rect[3]))
        pygame.draw.rect(self.surface, color, (x, y, right - x, bottom - y),
                         self.size(border) if border else 0,
                         border_radius=self.size(radius) if radius else -1)

    def ring(self, center, radius, color, width) -> None:
        pygame.draw.circle(self.surface, color, self.to_screen(center),
                           self.size(radius), self.size(width))

    def line(self, start, end, color, width) -> None:
        pygame.draw.line(self.surface, color, self.to_screen(start), self.to_screen(end),
                         self.size(width))

    def disc(self, center, radius, color) -> None:
        """Desenează un cerc cu margini netede; fiecare variantă se creează o singură dată."""
        key = (radius, color)
        if key not in self.discs:
            self.discs[key] = make_disc(color, self.size(radius))
        image = self.discs[key]
        self.surface.blit(image, image.get_rect(center=self.to_screen(center)))

    def text(self, content, size, color, bold=False, **position) -> None:
        """`position` este un singur ancoraj pygame, de exemplu center=(x, y)."""
        key = (size, bold)
        if key not in self.fonts:
            self.fonts[key] = pygame.font.SysFont(
                "dejavusans,segoeui,arial", self.size(size), bold=bold)
        image = self.fonts[key].render(content, True, color)
        ((anchor, pos),) = position.items()
        self.surface.blit(image, image.get_rect(**{anchor: self.to_screen(pos)}))


def make_disc(color, radius) -> pygame.Surface:
    """Creează un cerc cu margini netede (desenat mare, apoi micșorat)."""
    factor = 4
    size = 2 * radius * factor
    disc = pygame.Surface((size, size), pygame.SRCALPHA)
    disc.fill((*color, 0))
    pygame.draw.circle(disc, color, (size // 2, size // 2), size // 2)
    return pygame.transform.smoothscale(disc, (2 * radius, 2 * radius)).convert_alpha()
