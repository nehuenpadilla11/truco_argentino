from functools import wraps
import random

def solo_en_primera_ronda(metodo):
    @wraps(metodo)
    def wrapper(self, partida, *args, **kwargs):
        if partida.ronda_actual != 1: return False
        return metodo(self, partida, *args, **kwargs)
    return wrapper

class AdministradorReglas:
    # Cadena de escalada: qué nivel sigue después de cada uno.
    # vale_cuatro no tiene siguiente -> no se puede subir más.
    ESCALADA_TRUCO = {"no_cantado": "truco", "truco": "retruco", "retruco": "vale_cuatro"}

    def __init__(self):
        self.estado_truco_actual = "no_cantado"
        self.puntos_truco_aceptado = {"no_cantado": 1, "truco": 2, "retruco": 3, "vale_cuatro": 4}
        self.puntos_truco_rechazado = {"no_cantado": 1, "truco": 1, "retruco": 2, "vale_cuatro": 3}
        # Quién cantó el último nivel (el otro es quien puede responder).
        self.quien_canto_truco = None
        # A quién le toca responder ("humano", "bot" o None si no hay canto pendiente).
        self.turno_truco = None

    def reiniciar_mano(self):
        self.estado_truco_actual = "no_cantado"
        self.quien_canto_truco = None
        self.turno_truco = None

    def puede_cantar_truco(self, quien):
        """¿'quien' puede cantar/subir el truco ahora mismo?
        Regla real: solo puede subir el nivel quien NO cantó el nivel actual.
        Si nadie cantó nada todavía (no_cantado), cualquiera puede iniciar."""
        if self.estado_truco_actual == "vale_cuatro":
            return False
        if self.estado_truco_actual == "no_cantado":
            return True
        return self.quien_canto_truco != quien

    def cantar_truco(self, quien):
        """quien: 'humano' o 'bot'. Sube un nivel si está permitido."""
        if not self.puede_cantar_truco(quien):
            return False
        siguiente = self.ESCALADA_TRUCO.get(self.estado_truco_actual)
        if siguiente is None:
            return False
        self.estado_truco_actual = siguiente
        self.quien_canto_truco = quien
        # Le toca responder al otro jugador.
        self.turno_truco = "bot" if quien == "humano" else "humano"
        return True

    def responder_truco(self):
        """Limpia el turno de respuesta (ya se contestó: quiero / no quiero)."""
        self.turno_truco = None

    def label_boton_truco(self):
        """Texto del botón lateral: qué cantaría el humano si lo aprieta ahora
        (el SIGUIENTE nivel disponible, no el ya cantado)."""
        return {
            "no_cantado": "TRUCO",
            "truco": "RETRUCO",
            "retruco": "VALE 4",
            "vale_cuatro": "VALE 4",
        }[self.estado_truco_actual]

    def label_nivel_actual(self):
        """Texto del nivel YA cantado/vigente (para mostrar dentro del popup
        de respuesta, donde no corresponde mostrar el 'siguiente' nivel)."""
        return {
            "no_cantado": "TRUCO",
            "truco": "TRUCO",
            "retruco": "RETRUCO",
            "vale_cuatro": "VALE CUATRO",
        }[self.estado_truco_actual]

    def resolver_truco(self, quiso):
        return self.puntos_truco_aceptado[self.estado_truco_actual] if quiso else self.puntos_truco_rechazado[self.estado_truco_actual]

    def determinar_decision_truco_bot(self, mano_bot):
        """Decisión del bot con 3 vías posibles:
        'no_quiero', 'quiero' o 'quiero_y_subo'.
        Más exigente cuanto más alto es el nivel que se le canta."""
        carta_mas_fuerte = max([c.jerarquia for c in mano_bot], default=0)
        siguiente_nivel = self.ESCALADA_TRUCO.get(self.estado_truco_actual)

        # Umbral de jerarquía para aceptar, según qué nivel se le está cantando.
        umbrales_aceptar = {"truco": 4, "retruco": 7, "vale_cuatro": 9}
        umbral = umbrales_aceptar.get(self.estado_truco_actual, 4)

        if carta_mas_fuerte < umbral:
            return "no_quiero"

        # Si tiene mano muy fuerte y todavía se puede subir, a veces re-escala.
        if siguiente_nivel and carta_mas_fuerte >= 12 and random.random() < 0.5:
            return "quiero_y_subo"

        return "quiero"

    def sumar_puntos(self, partida, jugador, puntos):
        if jugador == "humano": partida.humano.puntos += puntos
        elif jugador == "bot": partida.bot.puntos += puntos

    def calcular_envido(self, mano):
        palos = [carta.palo.lower() for carta in mano]
        conteo_palos = {p: palos.count(p) for p in set(palos)}
        palo_repetido = next((p for p, c in conteo_palos.items() if c >= 2), None)
        
        if palo_repetido:
            cartas_mismo_palo = [c for c in mano if c.palo.lower() == palo_repetido]
            valores = [0 if c.numero >= 10 else c.numero for c in cartas_mismo_palo]
            valores.sort(reverse=True)
            return 20 + sum(valores[:2])
        return max([c.numero for c in mano if c.numero < 10], default=0)

    def calcular_puntos_falta_envido(self, partida):
        p_max = max(partida.humano.puntos, partida.bot.puntos)
        return partida.puntaje_maximo - p_max

    def procesar_duelo_envido(self, partida, tipo_grito, tantos_jugador, tantos_bot):
        if partida.envido_jugado or partida.ronda_actual != 1:
            return "Acción inválida: El envido solo se canta en la primera ronda.", 0, ""

        partida.envido_jugado = True
        bot_quiere = tantos_bot >= 23 or random.random() < 0.15
        
        if not bot_quiere:
            puntos_regalo = 1 if tipo_grito == "envido" else 2 
            self.sumar_puntos(partida, "humano", puntos_regalo)
            return f"{tipo_grito.upper()}: ELLOS {tantos_bot} | NOS {tantos_jugador} -> ¡NO QUIERO! Te llevás {puntos_regalo} pt(s).", puntos_regalo, "humano_por_no_quiero"

        puntos_en_juego = 2 if tipo_grito == "envido" else (3 if tipo_grito == "real_envido" else self.calcular_puntos_falta_envido(partida))
        
        if tantos_jugador > tantos_bot:
            self.sumar_puntos(partida, "humano", puntos_en_juego)
            return f"{tipo_grito.upper()}: NOS {tantos_jugador} | ELLOS {tantos_bot} -> ¡Ganaste {puntos_en_juego} pts!", puntos_en_juego, "humano"
        else:
            self.sumar_puntos(partida, "bot", puntos_en_juego)
            return f"{tipo_grito.upper()}: NOS {tantos_jugador} | ELLOS {tantos_bot} -> ¡Bot ganó {puntos_en_juego} pts!", puntos_en_juego, "bot"