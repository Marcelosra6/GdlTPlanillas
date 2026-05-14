# controlador/afpDAO.py
from util.conexionDB import ConexionDB
from modelo import AFP

class AFPDAO:
    def __init__(self, conexion: ConexionDB):
        self.conexion = conexion

    def listar_todos(self):
        query = "SELECT codigo, nombre, comision, tipo FROM afp ORDER BY codigo"
        resultados = self.conexion.ejecutar_query(query, fetchall=True)
        return [AFP(r['codigo'], r['nombre'], r['comision'], r['tipo']) for r in resultados]

    def obtener_por_id(self, codigo):
        query = "SELECT codigo, nombre, comision, tipo FROM afp WHERE codigo = %s"
        resultado = self.conexion.ejecutar_query(query, (codigo,), fetchone=True)
        if resultado:
            return AFP(resultado['codigo'], resultado['nombre'], resultado['comision'], resultado['tipo'])
        return None