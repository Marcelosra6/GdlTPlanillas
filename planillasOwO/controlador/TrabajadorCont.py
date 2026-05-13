from modelo.Trabajador import TrabajadorMod
from modelo.Sucursal import SucursalMod

class TrabajadorCont:
    def __init__(self):
        self.model = TrabajadorMod()
        self.sucursal_model = SucursalMod()

    def cargar_datos_iniciales(self):
        sucursales = self.sucursal_model.listar_sucursales()
        afps = self.sucursal_model.obtener_afps()
        return {
            "sucursales": sucursales if sucursales else [],
            "afps": afps if afps else []
        }

    def registrar_trabajador(self, datos):
        if len(datos.get('dni', '')) != 8:
            return {"success": False, "message": "El DNI debe tener 8 dígitos"}
        
        try:
            self.model.registrar(datos)
            return {"success": True, "message": "Trabajador registrado exitosamente"}
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}

    def refrescar_tabla(self):
        return self.model.listar_todos()
    
    def eliminar_trabajador(self, identificador):
        try:
            self.model.eliminar(identificador)
            return {"success": True, "message": "Trabajador eliminado"}
        except Exception as e:
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def buscar_trabajador(self, identificador):
        resultado = self.model.buscar_por_id(identificador)
        return resultado[0] if resultado else None