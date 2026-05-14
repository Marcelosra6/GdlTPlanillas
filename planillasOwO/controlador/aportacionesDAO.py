# controlador/aportacionesDAO.py
from util.conexionDB import ConexionDB
from modelo import Aportaciones

class AportacionesDAO:
    def __init__(self, conexion: ConexionDB):
        self.conexion = conexion

    def crear(self, essalud, seguro_vida):
        query = """
            INSERT INTO aportaciones (essalud, seguro_vida)
            VALUES (%s, %s)
            RETURNING codigo, total
        """
        resultado = self.conexion.ejecutar_query(query, (essalud, seguro_vida), fetchone=True, commit=True)
        return resultado['codigo'] if resultado else None