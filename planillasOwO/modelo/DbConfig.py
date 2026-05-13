import psycopg2
from psycopg2 import extras
from psycopg2 import pool
from contextlib import contextmanager

class DBConfigMod:
    _connection_pool = None
    _current_role = "admin"
    
    def __init__(self, rol="admin"):
        self.cambiar_rol(rol)

    @classmethod
    def cambiar_rol(cls, nuevo_rol):
        # Cierra el pool actual si existe
        if cls._connection_pool:
            cls._connection_pool.closeall()
            cls._connection_pool = None
        
        # Diccionario de contraseñas
        credenciales = {
            "admin": "$xtngtngtngshr",
            "rrhh": "rrhh987",
            "empleado": "empleado123"
        }
        
        # Validar que el rol existe
        if nuevo_rol.lower() not in credenciales:
            raise ValueError(f"Rol inválido: {nuevo_rol}. Roles permitidos: admin, rrhh, empleado")
        
        # Guardar el rol actual
        cls._current_role = nuevo_rol.lower()
        
        try:
            # Crear pool
            cls._connection_pool = pool.SimpleConnectionPool(
                1, 20,
                host="localhost",
                database="Sxtng",  
                user=cls._current_role,
                password=credenciales.get(cls._current_role),
                port="5432",
                client_encoding='UTF8'
            )
            print(f"Conexión establecida con rol: {cls._current_role}")
        except Exception as e:
            print(f"Error al conectar con rol {cls._current_role}: {e}")
            raise

    @classmethod
    def get_pool(cls):
        if cls._connection_pool is None:
            cls.cambiar_rol("admin")
        return cls._connection_pool
    
    @contextmanager
    def get_connection(self):
        """Obtener la conexión del pool"""
        pool = self.get_pool()
        conn = pool.getconn()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error en transacción: {e}")
            raise e
        finally:
            pool.putconn(conn)
    
    def execute_query(self, query, params=None):
        """Ejecuta una consulta SQL y retorna resultados"""
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                try:
                    cursor.execute(query, params)
                    if query.strip().upper().startswith('SELECT'):
                        results = cursor.fetchall()
                        return [dict(row) for row in results] if results else []
                    else:
                        # Para INSERT, UPDATE, DELETE, retornar número de filas afectadas
                        return cursor.rowcount
                except psycopg2.Error as e:
                    print(f"Error en query: {e}")
                    print(f"Query: {query}")
                    print(f"Params: {params}")
                    raise
            
    def call_procedure(self, proc_name, params=None):
        """Ejecuta un procedimiento almacenado y retorna resultado"""
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                try:
                    if params:
                        cursor.callproc(proc_name, params)
                    else:
                        cursor.callproc(proc_name)
                    
                    # Intentar obtener resultados si el procedimiento retorna algo
                    if cursor.description:
                        results = cursor.fetchall()
                        return results if results else True  # Retorna True si hay éxito
                    else:
                        # Para procedimientos que no retornan nada, asumimos éxito
                        return True
                        
                except psycopg2.Error as e:
                    print(f"Error en procedimiento {proc_name}: {e}")
                    print(f"Params: {params}")
                    # Re-lanzar la excepción para que el controlador la maneje
                    raise
    
    @classmethod
    def get_current_role(cls):
        return cls._current_role
    
    @classmethod
    def test_connection(cls):
        try:
            pool = cls.get_pool()
            conn = pool.getconn()
            with conn.cursor() as cursor:
                cursor.execute("SELECT current_user, version();")
                result = cursor.fetchone()
                print(f"Conexión exitosa - Usuario: {result[0]}")
                print(f"PostgreSQL: {result[1][:50]}...")
                return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            return False
        finally:
            if 'conn' in locals():
                pool.putconn(conn)