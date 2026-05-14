# modelo/usuario.py
class Usuario:
    def __init__(self, id=None, username=None, rol=None, dni_asociado=None):
        self.id = id
        self.username = username
        self.rol = rol
        self.dni_asociado = dni_asociado