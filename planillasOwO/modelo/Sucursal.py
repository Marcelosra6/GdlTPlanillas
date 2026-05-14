# modelo/sucursal.py
class Sucursal:
    def __init__(self, id=None, nombre=None, ciudad=None):
        self.id = id
        self.nombre = nombre
        self.ciudad = ciudad

    def __repr__(self):
        return f"<Sucursal {self.nombre} - {self.ciudad}>"