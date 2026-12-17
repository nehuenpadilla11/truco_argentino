from random import shuffle

class Carta:
    def __init__(self, numero, palo):
        self.numero = numero
        self.palo = palo
        self.jerarquia = self.calcular_jerarquia()

    def calcular_jerarquia(self):
        jerarquias_especiales = {
            (1, "espada"): 14, (1, "basto"): 13, (7, "espada"): 12, (7, "oro"): 11
        }
        if (self.numero, self.palo) in jerarquias_especiales:
            return jerarquias_especiales[(self.numero, self.palo)]
            
        jerarquias_normales = {
            3: 10, 2: 9, 1: 8, 12: 7, 11: 6, 10: 5, 7: 4, 6: 3, 5: 2, 4: 1
        }
        return jerarquias_normales[self.numero]   

    def __str__(self):
        return f"{self.numero} de {self.palo}"

class Mazo:
    def __init__(self):
        self.cartas = []
        self.crear_mazo()

    def crear_mazo(self):
        palos = ["espada", "basto", "oro", "copa"]
        numeros = [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]
        for palo in palos:
            for numero in numeros:
                self.cartas.append(Carta(numero, palo))
              
    def mezclar(self):
        shuffle(self.cartas)

    def repartir(self):
        return [self.cartas.pop(), self.cartas.pop(), self.cartas.pop()]