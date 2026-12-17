import pygame
import sys
import random
from carta import Mazo
from jugador import Humano, Bot
from reglas import AdministradorReglas
from sprite import CartaSprite
from interfaz import InterfazGrafica

class Partida:
    def __init__(self, puntaje_maximo=30, usar_flor=False):
        self.puntaje_maximo = puntaje_maximo
        self.usar_flor = usar_flor
        self.mazo = Mazo() 
        self.humano, self.bot = Humano("NOS"), Bot("ELLOS")
        self.reglas = AdministradorReglas()
        self.ronda_actual = 1
        self.victorias_humano, self.victorias_bot = 0, 0
        self.envido_jugado = False
    
    def iniciar_mano(self):
        self.mazo = Mazo()
        self.mazo.mezclar()
        self.humano.recibir_cartas(self.mazo.repartir())
        self.bot.recibir_cartas(self.mazo.repartir())
        self.ronda_actual = 1
        self.victorias_humano, self.victorias_bot = 0, 0
        self.reglas.reiniciar_mano()
        self.envido_jugado = False
        # Alternar mano en cada nueva mano
        self.quien_es_mano = "bot" if getattr(self, "quien_es_mano", "bot") == "humano" else "humano"
        # Quién lidera la vuelta actual (al empezar la mano, lidera el "mano")
        self.quien_lidera = self.quien_es_mano

    def jugar_carta_bot_lider(self):
        """El bot juega su carta cuando le toca liderar la vuelta (jugar primero)."""
        return self.bot.jugar_carta()

    def resolver_vuelta(self, carta_h, carta_b):
        ganador_vuelta = "Empate"
        if carta_h.jerarquia > carta_b.jerarquia:
            self.victorias_humano += 1
            ganador_vuelta = "Ganaste vos"
        elif carta_b.jerarquia > carta_h.jerarquia:
            self.victorias_bot += 1
            ganador_vuelta = "Ganó el Bot"

        self.ronda_actual += 1
        mano_terminada = (self.victorias_humano >= 2 or self.victorias_bot >= 2 or self.ronda_actual > 3)

        # Quién lidera la próxima vuelta: el que ganó esta vuelta,
        # o el "mano" de la mano si hubo parda.
        if ganador_vuelta == "Ganaste vos":
            self.quien_lidera = "humano"
        elif ganador_vuelta == "Ganó el Bot":
            self.quien_lidera = "bot"
        else:
            self.quien_lidera = self.quien_es_mano

        if mano_terminada:
            if self.victorias_humano > self.victorias_bot:
                ganador = "humano"
            elif self.victorias_bot > self.victorias_humano:
                ganador = "bot"
            else:
                # Parda en toda la mano: gana quien es "mano".
                ganador = self.quien_es_mano
            self.reglas.sumar_puntos(self, ganador, self.reglas.resolver_truco(quiso=True))
        return {"carta_humano": carta_h, "carta_bot": carta_b, "ganador_vuelta": ganador_vuelta, "mano_terminada": mano_terminada}

    def procesar_jugada(self, indice_humano):
        """El humano lidera la vuelta: juega su carta y el bot responde."""
        carta_h = self.humano.jugar_carta(indice_humano)
        carta_b = self.bot.jugar_carta()
        if not carta_h or not carta_b: return None
        return self.resolver_vuelta(carta_h, carta_b)

    def procesar_respuesta_humano(self, indice_humano, carta_b):
        """El bot ya jugó su carta (lideraba la vuelta): el humano responde."""
        carta_h = self.humano.jugar_carta(indice_humano)
        if not carta_h or not carta_b: return None
        return self.resolver_vuelta(carta_h, carta_b)

# --- AUXILIAR FIN DE PARTIDA ---
def chequear_fin_partida():
    global estado_juego, texto_resultado, mano_en_espera_reinicio
    if partida.humano.puntos >= partida.puntaje_maximo:
        estado_juego = "FIN_PARTIDA"
        texto_resultado = f"GANASTE. Llegaste a {partida.puntaje_maximo} puntos. ¡Sos un capo!"
    elif partida.bot.puntos >= partida.puntaje_maximo:
        estado_juego = "FIN_PARTIDA"
        texto_resultado = f"Ganó el Bot. Llegó a {partida.puntaje_maximo} puntos. Mejor suerte la próxima."

def intentar_jugada_bot_lider():
    """Si le toca liderar al bot (es mano, o ganó la vuelta anterior), juega
    su carta automáticamente y la deja en la mesa esperando tu respuesta."""
    global carta_bot_pendiente, texto_resultado
    if not partida or mano_en_espera_reinicio: return
    if partida.quien_lidera == "bot" and carta_bot_pendiente is None and partida.bot._mano:
        carta_bot_pendiente = partida.jugar_carta_bot_lider()
        mesa_bot.append(CartaSprite(carta_bot_pendiente, 210 + (len(mesa_bot) * 160), 120))
        texto_resultado = f"El Bot jugó primero: {carta_bot_pendiente}. Te toca a vos."

def bot_canta_truco_y_resuelve_popup():
    """El bot canta (sube) el truco y deja preparado el popup de respuesta
    para el humano. Centraliza el mensaje y el cambio de estado."""
    global texto_resultado, estado_juego
    partida.reglas.cantar_truco("bot")
    texto_resultado = f"¡El Bot cantó {partida.reglas.estado_truco_actual.replace('_', ' ').upper()}! ¿Qué hacés?"
    estado_juego = "RESPONDIENDO_TRUCO"

def resolver_no_quiero(jugador_que_no_quiso, jugador_que_gana):
    """Liquida la mano cuando alguien dice 'no quiero' al truco."""
    global texto_resultado, texto_totales, mano_en_espera_reinicio, tiempo_reinicio
    pts = partida.reglas.resolver_truco(quiso=False)
    partida.reglas.sumar_puntos(partida, jugador_que_gana, pts)
    quien_txt = "NOS" if jugador_que_no_quiso == "humano" else "ELLOS"
    gana_txt = "NOS suma" if jugador_que_gana == "NOS" else "ELLOS suma"
    texto_resultado = f"{quien_txt} dijo ¡NO QUIERO! {gana_txt} {pts} pt(s)."
    texto_totales = f"Puntos -> NOS: {partida.humano.puntos} / {partida.puntaje_maximo} | ELLOS: {partida.bot.puntos} / {partida.puntaje_maximo}"
    chequear_fin_partida()
    mano_en_espera_reinicio, tiempo_reinicio = True, pygame.time.get_ticks() + 2200

# --- CONTROLADOR PRINCIPAL ---
pygame.init()
pantalla = pygame.display.set_mode((950, 650))
pygame.display.set_caption("Truco Argentino")
reloj = pygame.time.Clock()

gui = InterfazGrafica()
estado_juego = "MENU"
puntaje_maximo, usar_flor = 30, False
partida, cartas_visuales_humano, mesa_humano, mesa_bot = None, [], [], []
texto_resultado, texto_totales = "¡Tu turno!", ""
mano_en_espera_reinicio, tiempo_reinicio, indice_carta_pendiente = False, 0, None
carta_bot_pendiente = None

corriendo = True
while corriendo:
    tiempo_actual = pygame.time.get_ticks()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT: corriendo = False
            
        if evento.type == pygame.MOUSEBUTTONDOWN:
            if estado_juego == "MENU":
                if gui.btn_puntos_15.collidepoint(evento.pos): puntaje_maximo = 15
                elif gui.btn_puntos_30.collidepoint(evento.pos): puntaje_maximo = 30
                elif gui.btn_flor_si.collidepoint(evento.pos): usar_flor = True
                elif gui.btn_flor_no.collidepoint(evento.pos): usar_flor = False
                elif gui.btn_iniciar.collidepoint(evento.pos):
                    partida = Partida(puntaje_maximo=puntaje_maximo, usar_flor=usar_flor)
                    partida.iniciar_mano()
                    cartas_visuales_humano = [CartaSprite(c, 150 + idx * 160, 460) for idx, c in enumerate(partida.humano._mano)]
                    texto_totales = f"Puntos -> NOS: 0 / {partida.puntaje_maximo} | ELLOS: 0 / {partida.puntaje_maximo}"
                    carta_bot_pendiente = None
                    estado_juego = "JUGANDO"
                    intentar_jugada_bot_lider()

            elif estado_juego == "JUGANDO" and not mano_en_espera_reinicio:
                # Clic en cartas
                for i, carta_sprite in enumerate(cartas_visuales_humano):
                    if carta_sprite.clic(evento.pos):
                        if carta_bot_pendiente is None and partida.reglas.estado_truco_actual == "no_cantado" and any(c.jerarquia >= 10 for c in partida.bot._mano) and random.random() > 0.4:
                            bot_canta_truco_y_resuelve_popup()
                            indice_carta_pendiente = i
                            break

                        if carta_bot_pendiente is not None:
                            resultado = partida.procesar_respuesta_humano(i, carta_bot_pendiente)
                            carta_bot_pendiente = None
                        else:
                            resultado = partida.procesar_jugada(i)

                        if resultado:
                            texto_resultado = f"NOS: {resultado['carta_humano']} | ELLOS: {resultado['carta_bot']} -> {resultado['ganador_vuelta']}"
                            if len(mesa_bot) == len(mesa_humano):
                                mesa_bot.append(CartaSprite(resultado['carta_bot'], 210 + (len(mesa_bot) * 160), 120))
                            carta_sprite.rect.x, carta_sprite.rect.y = 210 + (len(mesa_humano) * 160), 280
                            mesa_humano.append(carta_sprite)
                            cartas_visuales_humano.pop(i)
                            if resultado["mano_terminada"]:
                                texto_totales = f"Puntos -> NOS: {partida.humano.puntos} / {partida.puntaje_maximo} | ELLOS: {partida.bot.puntos} / {partida.puntaje_maximo}"
                                chequear_fin_partida()
                                mano_en_espera_reinicio, tiempo_reinicio = True, tiempo_actual + 2500
                            else:
                                intentar_jugada_bot_lider()
                        break
                
                # Clic en botones de envido delegados al cerebro de reglas
                grito = "envido" if gui.btn_envido.collidepoint(evento.pos) else ("real_envido" if gui.btn_real_envido.collidepoint(evento.pos) else ("falta_envido" if gui.btn_falta_envido.collidepoint(evento.pos) else None))
                if grito:
                    t_h = partida.reglas.calcular_envido(partida.humano._mano + [c.carta for c in mesa_humano])
                    t_b = partida.reglas.calcular_envido(partida.bot._mano + [c.carta for c in mesa_bot])
                    texto_resultado, _, _ = partida.reglas.procesar_duelo_envido(partida, grito, t_h, t_b)
                    texto_totales = f"Puntos -> NOS: {partida.humano.puntos} / {partida.puntaje_maximo} | ELLOS: {partida.bot.puntos} / {partida.puntaje_maximo}"
                    chequear_fin_partida()
                
                # Clic en Truco / Retruco / Vale Cuatro (el humano canta o sube la apuesta)
                elif gui.btn_truco.collidepoint(evento.pos):
                    if partida.reglas.puede_cantar_truco("humano"):
                        partida.reglas.cantar_truco("humano")
                        nivel_cantado = partida.reglas.estado_truco_actual.replace("_", " ").upper()

                        # El Bot analiza su mano antes de contestar: no_quiero / quiero / quiero_y_subo
                        decision_bot = partida.reglas.determinar_decision_truco_bot(partida.bot._mano)

                        if decision_bot == "no_quiero":
                            resolver_no_quiero("bot", "humano")
                        elif decision_bot == "quiero_y_subo":
                            partida.reglas.cantar_truco("bot")
                            nuevo_nivel = partida.reglas.estado_truco_actual.replace("_", " ").upper()
                            texto_resultado = f"¡{nivel_cantado}! El Bot dijo: ¡QUIERO Y SUBO A {nuevo_nivel}! ¿Qué hacés?"
                            estado_juego = "RESPONDIENDO_TRUCO"
                        else:
                            partida.reglas.responder_truco()
                            texto_resultado = f"¡{nivel_cantado}! El Bot miró sus cartas y dijo: ¡QUIERO!"
                    else:
                        texto_resultado = "No podés cantar ahora: le toca subir al Bot."
                
                # Clic en Mazo
                elif gui.btn_mazo.collidepoint(evento.pos):
                    pts = partida.reglas.resolver_truco(quiso=False)
                    partida.reglas.sumar_puntos(partida, "bot", pts)
                    texto_resultado, mano_en_espera_reinicio, tiempo_reinicio = f"Te fuiste al mazo. Bot suma {pts} pt(s).", True, tiempo_actual + 2000
                    texto_totales = f"Puntos -> NOS: {partida.humano.puntos} / {partida.puntaje_maximo} | ELLOS: {partida.bot.puntos} / {partida.puntaje_maximo}"
                    chequear_fin_partida()

            elif estado_juego == "FIN_PARTIDA":
                if gui.btn_jugar_de_nuevo.collidepoint(evento.pos):
                    estado_juego = "MENU"
                    partida, cartas_visuales_humano, mesa_humano, mesa_bot = None, [], [], []
                    texto_resultado, texto_totales = "¡Tu turno!", ""

            elif estado_juego == "RESPONDIENDO_TRUCO":
                # El humano responde a un canto/suba del Bot: Quiero / Quiero y subo / No quiero.
                puede_subir = partida.reglas.puede_cantar_truco("humano")
                clic_quiero    = gui.btn_quiero_truco.collidepoint(evento.pos)
                clic_subir     = puede_subir and gui.btn_subir_truco.collidepoint(evento.pos)
                clic_no_quiero = gui.btn_no_quiero_truco.collidepoint(evento.pos)

                if clic_subir:
                    partida.reglas.cantar_truco("humano")
                    nuevo_nivel = partida.reglas.estado_truco_actual.replace("_", " ").upper()
                    texto_resultado = f"¡Quiero y subo a {nuevo_nivel}! El Bot lo está pensando..."

                    decision_bot = partida.reglas.determinar_decision_truco_bot(partida.bot._mano)
                    if decision_bot == "no_quiero":
                        resolver_no_quiero("bot", "humano")
                        estado_juego = "JUGANDO"
                    elif decision_bot == "quiero_y_subo":
                        partida.reglas.cantar_truco("bot")
                        nivel_bot = partida.reglas.estado_truco_actual.replace("_", " ").upper()
                        texto_resultado = f"¡El Bot también subió! Ahora es {nivel_bot}. ¿Qué hacés?"
                        # Se queda en RESPONDIENDO_TRUCO para que el humano vuelva a decidir.
                    else:
                        partida.reglas.responder_truco()
                        texto_resultado = f"El Bot dijo: ¡QUIERO! Sigue la mano."
                        estado_juego = "JUGANDO"
                        if carta_bot_pendiente is None:
                            intentar_jugada_bot_lider()

                elif clic_quiero or clic_no_quiero:
                    if clic_quiero:
                        partida.reglas.responder_truco()
                        estado_juego = "JUGANDO"
                        if indice_carta_pendiente is not None:
                            resultado = partida.procesar_jugada(indice_carta_pendiente)
                            indice_carta_pendiente = None
                            if resultado:
                                texto_resultado = f"NOS: {resultado['carta_humano']} | ELLOS: {resultado['carta_bot']} -> {resultado['ganador_vuelta']}"
                                if len(mesa_bot) == len(mesa_humano):
                                    mesa_bot.append(CartaSprite(resultado['carta_bot'], 210 + (len(mesa_bot) * 160), 120))
                                c_spr = cartas_visuales_humano[0]
                                for cs in cartas_visuales_humano:
                                    if cs.carta == resultado['carta_humano']:
                                        c_spr = cs
                                        break
                                c_spr.rect.x, c_spr.rect.y = 210 + (len(mesa_humano) * 160), 280
                                mesa_humano.append(c_spr)
                                cartas_visuales_humano.remove(c_spr)
                                if resultado["mano_terminada"]:
                                    texto_totales = f"Puntos -> NOS: {partida.humano.puntos} / {partida.puntaje_maximo} | ELLOS: {partida.bot.puntos} / {partida.puntaje_maximo}"
                                    chequear_fin_partida()
                                    mano_en_espera_reinicio, tiempo_reinicio = True, tiempo_actual + 2500
                                else:
                                    intentar_jugada_bot_lider()
                        else:
                            texto_resultado = "¡Quiero! Sigue la mano."
                            if carta_bot_pendiente is None:
                                intentar_jugada_bot_lider()
                    else:
                        resolver_no_quiero("humano", "bot")
                        estado_juego = "JUGANDO"
                        indice_carta_pendiente = None

    if estado_juego == "FIN_PARTIDA" and mano_en_espera_reinicio:
        mano_en_espera_reinicio = False

    if estado_juego == "JUGANDO" and mano_en_espera_reinicio and tiempo_actual >= tiempo_reinicio:
        partida.iniciar_mano()
        cartas_visuales_humano = [CartaSprite(c, 150 + idx * 160, 460) for idx, c in enumerate(partida.humano._mano)]
        mesa_humano, mesa_bot, mano_en_espera_reinicio = [], [], False
        carta_bot_pendiente = None
        texto_resultado = "¡Nueva mano repartida! Te toca."
        intentar_jugada_bot_lider()

    if estado_juego == "MENU":
        gui.dibujar_menu(pantalla, puntaje_maximo, usar_flor)
    else:
        env_jugado    = partida.envido_jugado if partida else False
        truco_cant    = partida.reglas.estado_truco_actual != "no_cantado" if partida else False
        quien_mano    = getattr(partida, "quien_es_mano", "humano") if partida else "humano"
        mano_completa = partida.humano._mano + [c.carta for c in mesa_humano] if partida else []
        tantos        = partida.reglas.calcular_envido(mano_completa) if mano_completa else 0
        if estado_juego == "RESPONDIENDO_TRUCO":
            # Mientras hay un popup de respuesta abierto, el botón lateral no se usa:
            # se muestra el nivel YA cantado (no el siguiente) y queda deshabilitado.
            label_truco  = partida.reglas.label_nivel_actual() if partida else "TRUCO"
            truco_deshab = True
        else:
            label_truco  = partida.reglas.label_boton_truco() if partida else "TRUCO"
            truco_deshab = (not partida.reglas.puede_cantar_truco("humano")) if partida else False
        puede_subir   = partida.reglas.puede_cantar_truco("humano") if partida else False
        gui.dibujar_tablero(pantalla, texto_totales, texto_resultado, cartas_visuales_humano,
                            mesa_humano, mesa_bot, estado_juego, env_jugado, truco_cant,
                            quien_mano, tantos, label_truco, truco_deshab, puede_subir)
        
    pygame.display.update()
    reloj.tick(60)

pygame.quit()
sys.exit()