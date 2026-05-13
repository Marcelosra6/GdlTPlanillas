import tkinter as tk
from tkinter import ttk, messagebox

class PrincipalView(tk.Toplevel):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.title("Panel Principal - Gestión de Trabajadores")
        self.geometry("900x600") # Aumentamos un poco el tamaño
        
        # --- 1. Tabla (Treeview) ---
        self.tabla = ttk.Treeview(self, columns=("DNI", "Nombre", "Cargo", "Sucursal"), show="headings")
        self.tabla.heading("DNI", text="DNI")
        self.tabla.heading("Nombre", text="Nombre")
        self.tabla.heading("Cargo", text="Cargo")
        self.tabla.heading("Sucursal", text="Sucursal")
        
        # Ajuste de columnas
        self.tabla.column("DNI", width=100, anchor="center")
        self.tabla.column("Nombre", width=250)
        self.tabla.column("Cargo", width=150)
        self.tabla.column("Sucursal", width=150)
        
        self.tabla.pack(expand=True, fill="both", padx=10, pady=10)
        
        # --- 2. Barra de Botones CRUD ---
        self.frame_botones = tk.Frame(self)
        self.frame_botones.pack(fill="x", padx=10, pady=10)
        
        # Botones con estilo básico
        tk.Button(self.frame_botones, text="Nuevo Trabajador", bg="#666666", fg="white", 
                  command=self.abrir_formulario_nuevo).pack(side="left", padx=5)
        
        tk.Button(self.frame_botones, text="Editar Seleccionado", bg="#666666", fg="white", 
                  command=self.solicitar_edicion).pack(side="left", padx=5)
        
        tk.Button(self.frame_botones, text="Eliminar", bg="#666666", fg="white", 
                  command=self.solicitar_eliminacion).pack(side="left", padx=5)
        
        tk.Button(self.frame_botones, text="Refrescar Lista", 
                  command=self.controller.refrescar_tabla).pack(side="right", padx=5)

    def actualizar_tabla(self, lista_trabajadores):
        # Limpiar tabla
        for item in self.tabla.get_children():
            self.tabla.delete(item)
            
        if not lista_trabajadores:
            print("LISTA VACIA.")
            return

        # Insertar datos asegurando coincidencia de claves
        for t in lista_trabajadores:
            # Usamos .get() y pasamos minúsculas/mayúsculas por si acaso
            dni = t.get('dni') or t.get('DNI')
            nombre = t.get('nombre') or t.get('NOMBRE')
            cargo = t.get('cargo') or t.get('CARGO')
            sucursal = t.get('sucursal') or t.get('SUCURSAL')
            
            self.tabla.insert("", "end", values=(dni, nombre, cargo, sucursal))

    # --- Métodos de interacción que llamarán al controlador ---
    def abrir_formulario_nuevo(self):
        # Aquí llamarás a una nueva ventana de formulario
        print("Abriendo formulario de registro...")

    def solicitar_edicion(self):
        item_seleccionado = self.tabla.selection()
        if not item_seleccionado:
            messagebox.showwarning("Atención", "Selecciona un trabajador de la tabla")
            return
        
        valores = self.tabla.item(item_seleccionado)['values']
        print(f"Editando a: {valores[0]}") # valores[0] es el DNI

    def solicitar_eliminacion(self):
        item_seleccionado = self.tabla.selection()
        if not item_seleccionado:
            messagebox.showwarning("Atención", "Selecciona un trabajador para eliminar")
            return
        
        valores = self.tabla.item(item_seleccionado)['values']
        dni = valores[0]
        
        confirmar = messagebox.askyesno("Confirmar", f"¿Estás seguro de eliminar al trabajador con DNI {dni}?")
        if confirmar:
            self.controller.eliminar_trabajador(dni)

    def mostrar_mensaje(self, titulo, mensaje):
        messagebox.showinfo(titulo, mensaje)
