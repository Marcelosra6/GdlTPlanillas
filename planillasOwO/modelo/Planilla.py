# modelo/planilla.py
class Planilla:
    def __init__(self, codigo=None, dni_trabajador=None, sueldo_base=0,
                 asig_familiar=0, dcto_afp=0, aportaciones_id=None,
                 sueldo_neto=0, mes=0, anio=0, horas_extra_monto=0):
        self.codigo = codigo
        self.dni_trabajador = dni_trabajador
        self.sueldo_base = sueldo_base
        self.asig_familiar = asig_familiar
        self.dcto_afp = dcto_afp
        self.aportaciones_id = aportaciones_id
        self.sueldo_neto = sueldo_neto
        self.mes = mes
        self.anio = anio
        self.horas_extra_monto = horas_extra_monto