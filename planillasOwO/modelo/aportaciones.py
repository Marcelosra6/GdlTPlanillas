# modelo/aportaciones.py
class Aportaciones:
    def __init__(self, codigo=None, essalud=0, seguro_vida=0, total=0):
        self.codigo = codigo
        self.essalud = essalud
        self.seguro_vida = seguro_vida
        self.total = total