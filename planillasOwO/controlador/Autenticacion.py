from modelo import DbConfig

class AutenticacionCont:
    def __init__(self):
        self.db = DbConfig.DBConfigMod(rol="admin")

    def login(self, username, password):
        try: 
            query = """
                SELECT username, rol FROM usuarios WHERE username = %s 
                AND password_hash = crypt(%s, password_hash);
            """
            resultado = self.db.execute_query(query, (username, password))
            if resultado and len(resultado) > 0:
                    user_data = resultado[0]
                    print(f"Usuario {username} autenticado con rol: {user_data['rol']}")
                    
                    try:
                        self.db.cambiar_rol(user_data['rol'])
                    except Exception as e:
                        print(f"No se pudo cambiar el rol: {e}")
                        # Si falla, seguir con admin
                    
                    return user_data
            else:
                print(f"Credenciales inválidas para: {username}")
                return None

        except Exception as e:
            print(f"Error en login: {e}")
            import traceback
            traceback.print_exc()
            return None
        
    def verificar_permisos(self, rol, accion):#verificar rol de algn para usar el programa
            permisos = {
                'admin': ['*'],  # Todos los permisos
                'rrhh': ['ver_trabajadores', 'registrar_planilla', 'ver_reportes'],
                'empleado': ['ver_mis_datos', 'ver_mis_pagos']
            }
            
            if rol == 'admin':
                return True
            if accion in permisos.get(rol, []):
                return True
            return False