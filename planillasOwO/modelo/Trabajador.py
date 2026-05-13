from modelo.DbConfig import DBConfigMod

class TrabajadorMod(DBConfigMod):
    def __init__(self, rol="admin"):
        super().__init__(rol)
        
    def listar_todos(self):
        """Lista todos los trabajadores con sus relaciones"""
        try:
            query = "SELECT * FROM fn_listar_todos_trabajadores();"
            resultado = self.execute_query(query)
            print(f"DEBUG - TrabajadorMod.listar_todos: {len(resultado) if resultado else 0} registros")
            return resultado if resultado else []
        except Exception as e:
            print(f"Error en listar_todos: {e}")
            return []
    
    def registrar(self, datos):
        """
        Registra un nuevo trabajador con todos sus datos
        datos = {
            'dni', 'nombre', 'apellido_p', 'apellido_m', 
            'cargo', 'tipo_trabajo', 'afp_id', 
            'sueldo_base', 'asig_familiar', 'sucursal_id'
        }
        """
        # Validaciones de negocio
        if len(datos.get('dni', '')) != 8:
            raise ValueError("El DNI debe tener 8 dígitos")
        
        if datos.get('sueldo_base', 0) < 1025:
            raise ValueError("El sueldo base no puede ser menor a S/ 1025")
        
        # Verificar si el DNI ya existe
        if self.buscar_por_id(datos['dni']):
            raise ValueError(f"Ya existe un trabajador con DNI {datos['dni']}")
        
        try:
            # Usar el procedimiento almacenado
            params = (
                datos['dni'], datos['nombre'], datos['apellido_p'], 
                datos['apellido_m'], datos['cargo'], datos['tipo_trabajo'], 
                datos['afp_id'], datos['sueldo_base'], 
                datos['asig_familiar'], datos['sucursal_id']
            )
            resultado = self.call_procedure("sp_crear_trabajador_completo", params)
            return resultado is True or resultado is not None
        except Exception as e:
            print(f"Error en registrar: {e}")
            raise
    
    def actualizar(self, identificador, datos):
        """
        Actualiza un trabajador existente
        IMPORTANTE: Necesitas crear un procedimiento almacenado sp_actualizar_trabajador en PostgreSQL
        """
        try:
            # Alternativa: Usar UPDATE directo mientras creas el procedimiento
            query = """
                UPDATE trabajador 
                SET nombre = %s, apellido_p = %s, apellido_m = %s, 
                    cargo = %s, tipo_trabajo = %s, afp_id = %s, sucursal_id = %s
                WHERE dni = %s OR codigo = %s
                RETURNING dni;
            """
            params = (
                datos['nombre'], datos['apellido_p'], datos['apellido_m'],
                datos['cargo'], datos['tipo_trabajo'], datos['afp_id'],
                datos['sucursal_id'], identificador, identificador
            )
            resultado = self.execute_query(query, params)
            return resultado is not None and len(resultado) > 0
        except Exception as e:
            print(f"Error en actualizar: {e}")
            raise
    
    def eliminar(self, identificador):
        """Elimina un trabajador por DNI o código"""
        try:
            # Usar el procedimiento almacenado
            resultado = self.call_procedure("sp_eliminar_trabajador", (identificador,))
            return resultado is True or resultado is not None
        except Exception as e:
            print(f"Error en eliminar: {e}")
            raise

    def buscar_por_id(self, identificador):
        """Busca un trabajador por DNI o código"""
        try:
            query = "SELECT * FROM fn_buscar_trabajador(%s);"
            resultado = self.execute_query(query, (identificador,))
            return resultado if resultado else None
        except Exception as e:
            print(f"Error en buscar_por_id: {e}")
            return None
    
    def obtener_trabajadores_por_sucursal(self, sucursal_id):
        """Obtiene trabajadores filtrados por sucursal"""
        try:
            query = """
                SELECT t.*, s.nombre as sucursal_nombre, a.nombre as afp_nombre
                FROM trabajador t
                JOIN sucursal s ON t.sucursal_id = s.id
                LEFT JOIN afp a ON t.afp_id = a.codigo
                WHERE t.sucursal_id = %s
                ORDER BY t.apellido_p ASC;
            """
            return self.execute_query(query, (sucursal_id,))
        except Exception as e:
            print(f"Error en obtener_trabajadores_por_sucursal: {e}")
            return []
    
    def obtener_trabajadores_por_afp(self, afp_id):
        """Obtiene trabajadores filtrados por AFP"""
        try:
            query = """
                SELECT t.*, s.nombre as sucursal_nombre, a.nombre as afp_nombre
                FROM trabajador t
                LEFT JOIN sucursal s ON t.sucursal_id = s.id
                JOIN afp a ON t.afp_id = a.codigo
                WHERE t.afp_id = %s
                ORDER BY t.apellido_p ASC;
            """
            return self.execute_query(query, (afp_id,))
        except Exception as e:
            print(f"Error en obtener_trabajadores_por_afp: {e}")
            return []