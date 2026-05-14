# modelo/trabajador.py
class Trabajador:
    def __init__(self, dni=None, codigo=None, nombre=None, apellido_p=None,
                 apellido_m=None, fecha_ingreso=None, cargo=None, tipo_trabajo=None,
                 afp_id=None, sucursal_id=None):
        self.dni = dni
        self.codigo = codigo
        self.nombre = nombre
        self.apellido_p = apellido_p
        self.apellido_m = apellido_m
        self.fecha_ingreso = fecha_ingreso
        self.cargo = cargo
        self.tipo_trabajo = tipo_trabajo
        self.afp_id = afp_id
        self.sucursal_id = sucursal_id

    def nombre_completo(self):
        return f"{self.nombre} {self.apellido_p} {self.apellido_m}"