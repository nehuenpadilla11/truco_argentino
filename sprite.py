import pygame

class CartaSprite:
    def __init__(self, carta, x, y):
        self.carta = carta
        self.rect = pygame.Rect(x, y, 130, 185)

    def dibujar(self, pantalla):
        x, y, w, h = self.rect.x, self.rect.y, self.rect.width, self.rect.height
        pygame.draw.rect(pantalla, (12, 45, 20), (x + 3, y + 4, w, h), border_radius=10)
        pygame.draw.rect(pantalla, (250, 248, 242), self.rect, border_radius=10)
        pygame.draw.rect(pantalla, (35, 35, 40), self.rect, 2, border_radius=10)
        rect_interno = pygame.Rect(x + 8, y + 8, w - 16, h - 16)
        pygame.draw.rect(pantalla, (180, 180, 185), rect_interno, 1, border_radius=6)

        palo_nom = self.carta.palo.lower()
        if "oro" in palo_nom:
            color = (195, 140, 10)
            sigla_palo = "Or"
        elif "copa" in palo_nom:
            color = (160, 30, 30)
            sigla_palo = "Co"
        elif "basto" in palo_nom:
            color = (30, 100, 40)
            sigla_palo = "Ba"
        else:
            color = (30, 40, 65)
            sigla_palo = "Es"

        fuente_esquinas = pygame.font.SysFont("Arial", 15, bold=True)
        txt_idx = fuente_esquinas.render(f"{self.carta.numero} {sigla_palo}", True, color)
        pantalla.blit(txt_idx, (x + 14, y + 14))
        pantalla.blit(txt_idx, (x + w - 14 - txt_idx.get_width(), y + h - 28))

        cx, cy = x + w // 2, y + h // 2
        if "espada" in palo_nom:
            pygame.draw.line(pantalla, color, (cx, cy - 30), (cx, cy + 20), 5)
            pygame.draw.line(pantalla, color, (cx - 15, cy + 20), (cx + 15, cy + 20), 4)
            pygame.draw.line(pantalla, (80, 80, 80), (cx, cy + 20), (cx, cy + 33), 5)
        elif "basto" in palo_nom:
            pygame.draw.line(pantalla, color, (cx - 15, cy + 25), (cx + 15, cy - 25), 10)
            pygame.draw.circle(pantalla, color, (cx - 5, cy + 8), 7)
            pygame.draw.circle(pantalla, color, (cx + 5, cy - 8), 7)
        elif "oro" in palo_nom:
            pygame.draw.circle(pantalla, color, (cx, cy), 28, 3)
            pygame.draw.circle(pantalla, color, (cx, cy), 18)
            pygame.draw.circle(pantalla, (240, 200, 50), (cx, cy), 8)
        elif "copa" in palo_nom:
            pygame.draw.rect(pantalla, color, (cx - 18, cy - 20, 36, 25), border_radius=4)
            pygame.draw.line(pantalla, color, (cx, cy + 5), (cx, cy + 25), 6)
            pygame.draw.line(pantalla, color, (cx - 15, cy + 25), (cx + 15, cy + 25), 4)

    def clic(self, pos):
        return self.rect.collidepoint(pos)