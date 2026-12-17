import pygame

class InterfazGrafica:
    def __init__(self):
        self.COLOR_TAPETE      = (20, 80, 40)
        self.COLOR_BORDE_MESA  = (40, 25, 15)
        self.COLOR_MENU        = (28, 35, 48)
        self.COLOR_TEXTO       = (245, 245, 245)
        self.COLOR_BOTON_PASIVO = (70, 80, 90)
        self.BTN_ENVIDO        = (190, 140, 45)
        self.BTN_TRUCO         = (185, 75, 50)
        self.BTN_MAZO          = (130, 50, 50)
        self.BTN_FONDO_POPUP   = (35, 38, 45)
        self.BTN_DESHABILITADO = (50, 55, 60)

        self.fuente_menu   = pygame.font.SysFont("Helvetica", 24, bold=True)
        self.fuente_info   = pygame.font.SysFont("Helvetica", 20, bold=True)
        self.fuente_estado = pygame.font.SysFont("Helvetica", 24, bold=True)
        self.fuente_chica  = pygame.font.SysFont("Helvetica", 16, bold=True)

        self.btn_puntos_15 = pygame.Rect(250, 220, 200, 50)
        self.btn_puntos_30 = pygame.Rect(500, 220, 200, 50)
        self.btn_flor_si   = pygame.Rect(250, 370, 200, 50)
        self.btn_flor_no   = pygame.Rect(500, 370, 200, 50)
        self.btn_iniciar   = pygame.Rect(375, 490, 200, 55)

        self.btn_envido       = pygame.Rect(785, 150, 135, 42)
        self.btn_real_envido  = pygame.Rect(785, 202, 135, 42)
        self.btn_falta_envido = pygame.Rect(785, 254, 135, 42)
        self.btn_truco        = pygame.Rect(785, 316, 135, 42)
        self.btn_mazo         = pygame.Rect(785, 378, 135, 42)

        self.panel_popup         = pygame.Rect(275, 220, 400, 190)
        self.btn_quiero_truco    = pygame.Rect(290, 315, 130, 45)
        self.btn_subir_truco     = pygame.Rect(430, 315, 130, 45)
        self.btn_no_quiero_truco = pygame.Rect(570, 315, 130, 45)

        self.btn_jugar_de_nuevo = pygame.Rect(350, 390, 250, 55)

    def _dibujar_boton_estilizado(self, pantalla, rect, color_base, texto, fuente, deshabilitado=False):
        color = self.BTN_DESHABILITADO if deshabilitado else color_base
        sombra = tuple(max(0, c - 40) for c in color)
        pygame.draw.rect(pantalla, sombra, (rect.x, rect.y + 3, rect.width, rect.height), border_radius=8)
        pygame.draw.rect(pantalla, color, rect, border_radius=8)
        color_txt = (120, 125, 130) if deshabilitado else self.COLOR_TEXTO
        surf = fuente.render(texto, True, color_txt)
        pantalla.blit(surf, surf.get_rect(center=rect.center))

    def dibujar_menu(self, pantalla, puntaje_maximo, usar_flor):
        pantalla.fill(self.COLOR_MENU)
        tit = self.fuente_estado.render("CONFIGURACIÓN DE LA PARTIDA", True, self.COLOR_TEXTO)
        pantalla.blit(tit, (310, 80))
        pygame.draw.line(pantalla, (100, 110, 130), (250, 120), (700, 120), 2)

        lbl_p = self.fuente_info.render("¿A cuántos puntos jugamos?", True, (160, 170, 185))
        pantalla.blit(lbl_p, (250, 185))
        col_15 = (60, 150, 90) if puntaje_maximo == 15 else self.COLOR_BOTON_PASIVO
        col_30 = (60, 150, 90) if puntaje_maximo == 30 else self.COLOR_BOTON_PASIVO
        self._dibujar_boton_estilizado(pantalla, self.btn_puntos_15, col_15, "15 Puntos", self.fuente_menu)
        self._dibujar_boton_estilizado(pantalla, self.btn_puntos_30, col_30, "30 Puntos", self.fuente_menu)

        lbl_f = self.fuente_info.render("¿Se juega con Flor?", True, (160, 170, 185))
        pantalla.blit(lbl_f, (250, 335))
        col_si = (60, 150, 90) if usar_flor else self.COLOR_BOTON_PASIVO
        col_no = (60, 150, 90) if not usar_flor else self.COLOR_BOTON_PASIVO
        self._dibujar_boton_estilizado(pantalla, self.btn_flor_si, col_si, "Con Flor", self.fuente_menu)
        self._dibujar_boton_estilizado(pantalla, self.btn_flor_no, col_no, "Sin Flor", self.fuente_menu)

        self._dibujar_boton_estilizado(pantalla, self.btn_iniciar, (220, 130, 30), "¡EMPEZAR!", self.fuente_estado)

    def dibujar_tablero(self, pantalla, totales, resultado, cartas_humanas,
                        mesa_h, mesa_b, estado, envido_jugado=False, truco_cantado=False,
                        quien_es_mano="humano", tantos_envido=0,
                        label_truco="TRUCO", truco_deshabilitado=False, puede_subir_truco=False):
        pantalla.fill(self.COLOR_BORDE_MESA)
        pygame.draw.rect(pantalla, self.COLOR_TAPETE, (25, 25, 900, 600), border_radius=15)
        pygame.draw.line(pantalla, (15, 60, 30), (760, 25), (760, 625), 3)

        pantalla.blit(self.fuente_info.render(totales, True, (210, 230, 210)), (45, 40))
        pantalla.blit(self.fuente_estado.render(resultado, True, (255, 235, 140)), (45, 75))

        color_mano = (255, 215, 0) if quien_es_mano == "humano" else (200, 100, 100)
        label_mano = "MANO: NOS" if quien_es_mano == "humano" else "MANO: ELLOS"
        pantalla.blit(self.fuente_chica.render(label_mano, True, color_mano), (620, 42))
        pantalla.blit(self.fuente_chica.render(f"Tus tantos: {tantos_envido}", True, (160, 210, 160)), (620, 65))

        self._dibujar_boton_estilizado(pantalla, self.btn_envido,       self.BTN_ENVIDO, "ENVIDO",    self.fuente_info, deshabilitado=envido_jugado)
        self._dibujar_boton_estilizado(pantalla, self.btn_real_envido,  self.BTN_ENVIDO, "REAL ENV",  self.fuente_info, deshabilitado=envido_jugado)
        self._dibujar_boton_estilizado(pantalla, self.btn_falta_envido, self.BTN_ENVIDO, "FALTA ENV", self.fuente_info, deshabilitado=envido_jugado)
        self._dibujar_boton_estilizado(pantalla, self.btn_truco, self.BTN_TRUCO, label_truco, self.fuente_info, deshabilitado=truco_deshabilitado)
        self._dibujar_boton_estilizado(pantalla, self.btn_mazo,  self.BTN_MAZO,  "MAZO",      self.fuente_info)
        for i in range(3 - len(mesa_b)):
            r = pygame.Rect(150 + i * 160, 120, 130, 185)
            pygame.draw.rect(pantalla, (12, 45, 20),    (r.x+3, r.y+4, r.width, r.height), border_radius=10)
            pygame.draw.rect(pantalla, (165, 40, 40),   r, border_radius=10)
            pygame.draw.rect(pantalla, (245, 245, 245), r, 2, border_radius=10)
            pygame.draw.line(pantalla, (200, 80, 80),   (r.x, r.y), (r.x+r.width, r.y+r.height), 1)

        for carta in cartas_humanas: carta.dibujar(pantalla)
        for carta in mesa_h:         carta.dibujar(pantalla)
        for carta in mesa_b:         carta.dibujar(pantalla)
        if estado == "RESPONDIENDO_TRUCO":
            filtro = pygame.Surface((950, 650), pygame.SRCALPHA)
            filtro.fill((0, 0, 0, 100))
            pantalla.blit(filtro, (0, 0))
            pygame.draw.rect(pantalla, self.BTN_FONDO_POPUP, self.panel_popup, border_radius=12)
            pygame.draw.rect(pantalla, (100, 110, 130),      self.panel_popup, 2, border_radius=12)
            txt = self.fuente_menu.render(f"¡EL BOT CANTÓ {label_truco}!", True, (255, 215, 0))
            pantalla.blit(txt, txt.get_rect(centerx=475, y=255))
            self._dibujar_boton_estilizado(pantalla, self.btn_quiero_truco, (40, 140, 60), "QUIERO", self.fuente_chica)
            self._dibujar_boton_estilizado(pantalla, self.btn_subir_truco, (60, 100, 170), "QUIERO Y SUBO", self.fuente_chica, deshabilitado=not puede_subir_truco)
            self._dibujar_boton_estilizado(pantalla, self.btn_no_quiero_truco, (160, 45, 45), "NO QUIERO", self.fuente_chica)

        elif estado == "FIN_PARTIDA":
            filtro = pygame.Surface((950, 650), pygame.SRCALPHA)
            filtro.fill((0, 0, 0, 160))
            pantalla.blit(filtro, (0, 0))
            gano_humano = "GANASTE" in resultado
            color_titulo = (80, 220, 100) if gano_humano else (220, 80, 80)
            titulo = "¡GANASTE LA PARTIDA!" if gano_humano else "PERDISTE LA PARTIDA"
            surf_tit = self.fuente_estado.render(titulo, True, color_titulo)
            pantalla.blit(surf_tit, surf_tit.get_rect(centerx=475, y=240))
            surf_msg = self.fuente_info.render(resultado, True, (245, 245, 245))
            pantalla.blit(surf_msg, surf_msg.get_rect(centerx=475, y=290))
            self._dibujar_boton_estilizado(pantalla, self.btn_jugar_de_nuevo, (220, 130, 30), "JUGAR DE NUEVO", self.fuente_estado)