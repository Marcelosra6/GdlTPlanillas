# controlador/autenticacion.py
from util.conexionDB import ConexionDB

class Autenticacion:
    def __init__(self):
        self.conexion_actual = None
        self.usuario_actual = None
        self.rol_actual = None
        self.dni_asociado = None

    def login(self, username, password, host='localhost', port=5432, dbname='db_planilla'):
        """Autentica usando usuarios de PostgreSQL (administrador, rrhh, empleado)."""
        try:
            # Intentar conectar con las credenciales dadas
            temp_conexion = ConexionDB(username, password)
            
            # Verificar que la conexión se estableció correctamente
            if temp_conexion.obtener_conexion() is None:
                return False
                
            # Si llegamos aquí, la conexión fue exitosa -> usuario válido
            self.conexion_actual = temp_conexion
            self.usuario_actual = username
            self.rol_actual = username   # El rol es el mismo nombre de usuario en BD

            # (Opcional) Obtener el DNI asociado desde la tabla 'usuarios' si existe
            try:
                query = "SELECT dni_asociado FROM usuarios WHERE username = %s"
                resultado = self.conexion_actual.ejecutar_query(query, (username,), fetchone=True)
                if resultado:
                    self.dni_asociado = resultado['dni_asociado']
            except Exception as e:
                # Si no existe la tabla o no hay registro, ignorar
                print(f"Info: No se pudo obtener DNI asociado - {e}")
                pass

            return True
        except Exception as e:
            print(f"Error de autenticación: {e}")
            return False

    def get_conexion(self):
        return self.conexion_actual

    def get_rol(self):
        return self.rol_actual

    def get_dni_asociado(self):
        return self.dni_asociado

    def logout(self):
        if self.conexion_actual:
            self.conexion_actual.cerrar()
            self.conexion_actual = None
        self.usuario_actual = None
        self.rol_actual = None
        self.dni_asociado = None