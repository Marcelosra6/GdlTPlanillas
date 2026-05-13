from modelo.DbConfig import DBConfigMod

class SucursalMod(DBConfigMod):
    def __init__(self, rol="admin"):
        super().__init__(rol)
        
    def listar_sucursales(self):
        """Lista todas las sucursales"""
        try:
            query = "SELECT * FROM fn_listar_sucursales();"
            return self.execute_query(query)
        except Exception as e:
            print(f"Error en listar_sucursales: {e}")
            return []
    
    def obtener_afps(self):
        """Obtiene todas las AFPs"""
        try:
            query = "SELECT * FROM fn_obtener_afps();"
            return self.execute_query(query)
        except Exception as e:
            print(f"Error en obtener_afps: {e}")
            return []
    
    def obtener_sucursal_por_id(self, sucursal_id):
        """Obtiene una sucursal por su ID"""
        try:
            query = "SELECT * FROM sucursal WHERE id = %s;"
            resultado = self.execute_query(query, (sucursal_id,))
            return resultado[0] if resultado else None
        except Exception as e:
            print(f"Error en obtener_sucursal_por_id: {e}")
            return None
    
    def obtener_afp_por_codigo(self, codigo):
        """Obtiene una AFP por su código"""
        try:
            query = "SELECT * FROM afp WHERE codigo = %s;"
            resultado = self.execute_query(query, (codigo,))
            return resultado[0] if resultado else None
        except Exception as e:
            print(f"Error en obtener_afp_por_codigo: {e}")
            return None