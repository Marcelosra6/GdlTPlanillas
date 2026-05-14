# modelo/afp.py
class AFP:
    def __init__(self, codigo=None, nombre=None, comision=None, tipo=None):
        self.codigo = codigo
        self.nombre = nombre
        self.comision = comision
        self.tipo = tipo

    def __repr__(self):
        return f"<AFP {self.nombre}>"