import tkinter as tk
from vista.Login import LoginView
from vista.Principal import PrincipalView
from controlador.Autenticacion import AutenticacionCont
from controlador.TrabajadorCont import TrabajadorCont

class App:
    def __init__(self):
        self.auth_controller = AutenticacionCont()        
        self.login_window = LoginView(self.auth_controller)
        self.login_window.intentar_login = self.verificar_acceso
        
        self.login_window.mainloop()

    def verificar_acceso(self):
        user = self.login_window.entry_user.get()
        pw = self.login_window.entry_pass.get()
        
        usuario = self.auth_controller.login(user, pw)
        
        if usuario:
            print(f"Bienvenido {usuario['username']} - Rol: {usuario['rol']}")
            self.login_window.destroy()
            self.abrir_sistema_principal(usuario)
        else:
            from tkinter import messagebox
            messagebox.showerror("Error", "Credenciales incorrectas")

    def abrir_sistema_principal(self, info_usuario):
        root = tk.Tk()
        root.withdraw()         
        vista_principal = PrincipalView(None) # Se vincula en la siguiente línea
        ctrl_trabajador = TrabajadorCont(vista_principal)
        vista_principal.controller = ctrl_trabajador
        
        ctrl_trabajador.refrescar_tabla()
        vista_principal.mainloop()

if __name__ == "__main__":
    App()
