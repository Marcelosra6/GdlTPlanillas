# test_connection.py
from modelo.DbConfig import DBConfigMod
from controlador.Autenticacion import AutenticacionCont

def test_connections():
    print("=" * 50)
    print("PRUEBA DE CONEXIONES")
    print("=" * 50)
    
    # Probar conexión directa con cada rol
    for rol in ["admin", "rrhh", "empleado"]:
        try:
            db = DBConfigMod(rol=rol)
            with db.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT current_user")
                    user = cursor.fetchone()[0]
                    print(f"✅ Rol '{rol}' conectado como: {user}")
        except Exception as e:
            print(f"❌ Rol '{rol}' falló: {e}")

def test_login():
    print("\n" + "=" * 50)
    print("PRUEBA DE LOGIN")
    print("=" * 50)
    
    auth = AutenticacionCont()
    
    # Probar credenciales existentes
    test_users = [
        ("marcelo", "nigga123"),
        ("laura.rrhh", "rrhh2024"),
        ("carlos.empleado", "empleado123")
    ]
    
    for username, password in test_users:
        result = auth.login(username, password)
        if result:
            print(f"✅ Login exitoso: {username} -> Rol: {result['rol']}")
        else:
            print(f"❌ Login fallido: {username}")

if __name__ == "__main__":
    test_connections()
    test_login()