import tkinter as tk
from tkinter import messagebox


class LoginView(tk.Tk):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("LOGIN")
        self.geometry("300x250")
        self.center_window()

        self.user_var = tk.StringVar()
        self.pass_var = tk.StringVar()

        # Componentes
        tk.Label(self, text="Usuario:", font=("Arial", 10)).pack(pady=(20, 5))
        self.entry_user = tk.Entry(self, textvariable=self.user_var, width=25)
        self.entry_user.pack(pady=5)
        
        tk.Label(self, text="Password:", font=("Arial", 10)).pack(pady=5)
        self.entry_pass = tk.Entry(self, textvariable=self.pass_var, show="*", width=25)
        self.entry_pass.pack(pady=5)
        
        self.entry_pass.bind('<Return>', lambda event: self.intentar_login())
        
        tk.Button(self, text="Entrar", command=self.intentar_login, 
                 bg="#4CAF50", fg="white", width=15).pack(pady=20)
        
        self.status_label = tk.Label(self, text="", fg="red")
        self.status_label.pack()

    def center_window(self):#centrar
        self.update_idletasks()
        width = 300
        height = 250
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def intentar_login(self):
        user = self.entry_user.get()
        pw = self.entry_pass.get()
        # Llamamos al controlador
        usuario_validado = self.controller.login(user, pw)
        if not user or not pw:
            messagebox.showwarning("Ingrese usuario y contraseña...")
            return
        try:#validacion
            usuario_validado = self.controller.login(user, pw)
            
            if usuario_validado:
                self.status_label.config(text="Entrado...")
                self.update()
                self.after(500, self.abrir_sistema)  # Esperar medio segundo
            else:
                self.status_label.config(text="")
                messagebox.showerror("Credenciales incorrectas...")
                self.entry_pass.delete(0, tk.END)
                self.entry_pass.focus()
                
        except Exception as e:
            self.status_label.config(text="")
            messagebox.showerror("Error", f"Error al conectar: {str(e)}")
            print(f"Error detallado: {e}")
            import traceback
            traceback.print_exc()
    
    def abrir_sistema(self):
        self.destroy()  # Cerrar login
        if hasattr(self.controller, 'abrir_vista_principal'):
            self.controller.abrir_vista_principal()
