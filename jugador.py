import random
from abc import ABC, abstractmethod

class Jugador(ABC):
    def __init__(self, nombre):
        self.nombre = nombre
        self._mano = []
        self.puntos = 0
    
    def recibir_cartas(self, cartas):
        self._mano = cartas
    
    @abstractmethod
    def jugar_carta(self, *args):
        pass

class Humano(Jugador):
    def jugar_carta(self, indice):
        if 0 <= indice < len(self._mano):
            return self._mano.pop(indice)
        return None

class Bot(Jugador):
    def jugar_carta(self, indice=None):
        if indice is None and len(self._mano) > 0:
            indice = random.randint(0, len(self._mano) - 1)
        if 0 <= indice < len(self._mano):
            return self._mano.pop(indice)
        return None