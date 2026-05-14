# util/conexionDB.py
import psycopg2
from psycopg2 import sql, extras
from config import DB_CONFIG

class ConexionDB:
    """Gestor de conexión a PostgreSQL con credenciales dinámicas."""
    _instance = None

    def __new__(cls, user=None, password=None):
        if cls._instance is None:
            cls._instance = super(ConexionDB, cls).__new__(cls)
            cls._instance._conn = None
        return cls._instance

    def __init__(self, user=None, password=None):
        # Solo conectar si tenemos usuario y contraseña y no estamos ya conectados
        if user and password and self._conn is None:
            self._conectar(user, password)

    def _conectar(self, user, password):
        try:
            self._conn = psycopg2.connect(
                host=DB_CONFIG['host'],
                port=DB_CONFIG['port'],
                dbname=DB_CONFIG['dbname'],
                user=user,
                password=password,
                client_encoding='UTF8'
            )
            self._conn.autocommit = False
        except psycopg2.Error as e:
            codigo = e.pgcode if hasattr(e, 'pgcode') else None
            if codigo == '28P01':
                raise Exception("Contraseña incorrecta para el usuario.")
            elif codigo == '28000':
                raise Exception(f"El usuario '{user}' no existe en la base de datos.")
            else:
                raise Exception(f"Error de conexión (código {codigo}). Verifique usuario y contraseña.")
        except Exception as e:
            raise Exception(f"No se pudo conectar a la base de datos: {str(e)}")

    def obtener_conexion(self):
        return self._conn

    def ejecutar_query(self, query, params=None, fetchone=False, fetchall=False, commit=False):
        """Ejecuta una consulta y retorna resultados según flags."""
        if self._conn is None:
            raise Exception("No hay conexión activa. Debe iniciar sesión primero.")
        
        try:
            with self._conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
                cur.execute(query, params)
                if commit:
                    self._conn.commit()
                if fetchone:
                    return cur.fetchone()
                if fetchall:
                    return cur.fetchall()
                return None
        except Exception as e:
            if self._conn:
                self._conn.rollback()
            raise e

    def cerrar(self):
        if self._conn:
            self._conn.close()
            self._conn = None

    def __del__(self):
        self.cerrar()