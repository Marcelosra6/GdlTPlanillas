# vista/login.py
import tkinter as tk
from tkinter import ttk, messagebox
from controlador.autenticacion import Autenticacion
from vista.principal import VentanaPrincipal

class VentanaLogin:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Sistema de Planilla - Login")
        self.root.geometry("450x350")
        self.root.resizable(False, False)

        self.auth = Autenticacion()

        # Variables
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        self._crear_widgets()
        self.root.bind('<Return>', lambda e: self.iniciar_sesion())

    def _crear_widgets(self):
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # Información de usuarios válidos
        info_texto = """Usuarios del sistema:

        • administrador  (contraseña: $xtngtngtngshr)
        • rrhh           (contraseña: rrhh987)
        • empleado       (contraseña: empleado123)

        Nota: Los usuarios son los de PostgreSQL,
        no los de la tabla usuarios."""
                
        info_label = ttk.Label(frame, text=info_texto, foreground="gray", justify=tk.LEFT)
        info_label.grid(row=0, column=0, columnspan=2, pady=10, sticky=tk.W)

        ttk.Separator(frame, orient='horizontal').grid(row=1, column=0, columnspan=2, sticky="ew", pady=10)

        ttk.Label(frame, text="Usuario:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(frame, textvariable=self.username_var, width=30).grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Contraseña:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(frame, textvariable=self.password_var, show="*", width=30).grid(row=3, column=1, pady=5)

        btn_login = ttk.Button(frame, text="Ingresar", command=self.iniciar_sesion)
        btn_login.grid(row=4, column=0, columnspan=2, pady=20)

    def iniciar_sesion(self):
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            messagebox.showerror("Error", "Ingrese usuario y contraseña")
            return

        if self.auth.login(username, password):
            self.root.destroy()
            app = VentanaPrincipal(self.auth)
            app.run()
        else:
            messagebox.showerror("Error", "Credenciales inválidas.\nUse:\n- administrador\n- rrhh\n- empleado")

    def run(self):
        self.root.mainloop()