from modelo.Planilla import PlanillaMod

class PlanillaCont:
    def __init__(self):
        self.model = PlanillaMod()
    
    def generar_pago(self, dni, sueldo, asig_fam, afp_id, mes, anio):
        try:
            resultado = self.model.registrar_pago(dni, sueldo, asig_fam, afp_id, mes, anio)
            return {"success": True, "message": "Planilla registrada correctamente"}
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}

    def mostrar_reporte_costos(self):
        """Retorna datos del reporte por sucursal"""
        return self.model.reporte_por_sucursal()

    def mostrar_top_pagados(self):
        """Retorna ranking top 3"""
        return self.model.ver_ranking_top3()