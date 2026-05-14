# vista/principal.py
import tkinter as tk
from tkinter import ttk, messagebox
from controlador import TrabajadorDAO, AFPDAO, SucursalDAO, PlanillaDAO
from vista.formularioTrabajador import FormularioTrabajador

class VentanaPrincipal:
    def __init__(self, auth):
        self.auth = auth
        self.conexion = auth.get_conexion()
        self.rol = auth.get_rol()

        self.trabajador_dao = TrabajadorDAO(self.conexion)
        self.afp_dao = AFPDAO(self.conexion)
        self.sucursal_dao = SucursalDAO(self.conexion)
        self.planilla_dao = PlanillaDAO(self.conexion)

        self.root = tk.Tk()
        self.root.title(f"Sistema de Planilla - Rol: {self.rol}")
        self.root.geometry("900x600")

        self._crear_menu()
        self._crear_widgets()

    def _crear_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Menú Trabajadores
        menu_trabajador = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Trabajadores", menu=menu_trabajador)
        if self.rol in ('administrador', 'RRHH'):
            menu_trabajador.add_command(label="Nuevo Trabajador", command=self.nuevo_trabajador)
            menu_trabajador.add_command(label="Editar Trabajador", command=self.editar_trabajador)
            menu_trabajador.add_command(label="Eliminar Trabajador", command=self.eliminar_trabajador)
            menu_trabajador.add_separator()
        menu_trabajador.add_command(label="Listar Trabajadores", command=self.listar_trabajadores)
        menu_trabajador.add_command(label="Buscar Trabajador", command=self.buscar_trabajador)

        # Menú Planilla (solo admin y RRHH)
        if self.rol in ('administrador', 'RRHH'):
            menu_planilla = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="Planilla", menu=menu_planilla)
            menu_planilla.add_command(label="Ver Detalle de Pagos", command=self.ver_detalle_pagos)
            menu_planilla.add_command(label="Actualizar Sueldo Base", command=self.actualizar_sueldo)

        # Menú Ayuda
        menu_ayuda = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=menu_ayuda)
        menu_ayuda.add_command(label="Acerca de", command=self.acerca_de)
        menu_ayuda.add_command(label="Cerrar Sesión", command=self.cerrar_sesion)

    def _crear_widgets(self):
        # Área de contenido (Treeview para listados)
        self.frame_contenido = ttk.Frame(self.root)
        self.frame_contenido.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(self.frame_contenido, columns=("col1","col2","col3","col4","col5"), show="headings")
        self.tree.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(self.frame_contenido, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Botón refresh
        btn_refresh = ttk.Button(self.root, text="Refrescar Lista", command=self.listar_trabajadores)
        btn_refresh.pack(pady=5)

        self.listar_trabajadores()  # carga inicial

    def listar_trabajadores(self):
        # Limpiar tree
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Configurar columnas
        self.tree["columns"] = ("DNI", "Código", "Nombre Completo", "Cargo", "Tipo")
        self.tree.heading("DNI", text="DNI")
        self.tree.heading("Código", text="Código")
        self.tree.heading("Nombre Completo", text="Nombre")
        self.tree.heading("Cargo", text="Cargo")
        self.tree.heading("Tipo", text="Tipo Trabajo")
        self.tree.column("DNI", width=100)
        self.tree.column("Código", width=120)
        self.tree.column("Nombre Completo", width=250)
        self.tree.column("Cargo", width=150)
        self.tree.column("Tipo", width=100)

        trabajadores = self.trabajador_dao.listar_todos()
        for t in trabajadores:
            self.tree.insert("", tk.END, values=(
                t.dni, t.codigo, t.nombre_completo(), t.cargo, t.tipo_trabajo
            ))

    def nuevo_trabajador(self):
        FormularioTrabajador(self.root, self.trabajador_dao, self.afp_dao, self.sucursal_dao, modo="nuevo")
        self.listar_trabajadores()

    def editar_trabajador(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un trabajador de la lista")
            return
        item = self.tree.item(seleccion[0])
        dni = item['values'][0]
        # Obtener datos completos
        trabajador = next((t for t in self.trabajador_dao.listar_todos() if t.dni == dni), None)
        if trabajador:
            FormularioTrabajador(self.root, self.trabajador_dao, self.afp_dao, self.sucursal_dao,
                                 modo="editar", trabajador=trabajador)
            self.listar_trabajadores()

    def eliminar_trabajador(self):
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione un trabajador")
            return
        item = self.tree.item(seleccion[0])
        dni = item['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar al trabajador {item['values'][2]}?"):
            try:
                self.trabajador_dao.eliminar(dni)
                messagebox.showinfo("Éxito", "Trabajador eliminado")
                self.listar_trabajadores()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {e}")

    def buscar_trabajador(self):
        ventana_buscar = tk.Toplevel(self.root)
        ventana_buscar.title("Buscar Trabajador")
        ventana_buscar.geometry("400x200")
        tk.Label(ventana_buscar, text="Ingrese DNI o Código:").pack(pady=10)
        entry = tk.Entry(ventana_buscar, width=30)
        entry.pack()
        resultado_text = tk.Text(ventana_buscar, height=5, width=50)
        resultado_text.pack(pady=10)

        def buscar():
            texto = entry.get().strip()
            if texto:
                data = self.trabajador_dao.buscar(texto)
                resultado_text.delete(1.0, tk.END)
                if data:
                    resultado_text.insert(tk.END,
                        f"DNI: {data['dni']}\nCódigo: {data['codigo']}\nNombre: {data['nombre_completo']}\nCargo: {data['cargo']}\nSucursal: {data['sucursal']}")
                else:
                    resultado_text.insert(tk.END, "No encontrado")
        tk.Button(ventana_buscar, text="Buscar", command=buscar).pack()

    def ver_detalle_pagos(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Detalle de Pagos")
        ventana.geometry("900x500")
        tree = ttk.Treeview(ventana, show="headings")
        tree.pack(fill=tk.BOTH, expand=True)
        datos = self.planilla_dao.listar_detalle_pagos()
        if datos:
            columnas = list(datos[0].keys())
            tree["columns"] = columnas
            for col in columnas:
                tree.heading(col, text=col)
                tree.column(col, width=100)
            for fila in datos:
                tree.insert("", tk.END, values=list(fila.values()))
        else:
            tk.Label(ventana, text="No hay datos de planilla").pack()

    def actualizar_sueldo(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Actualizar Sueldo Base")
        ventana.geometry("400x200")
        tk.Label(ventana, text="DNI del trabajador:").pack(pady=5)
        entry_dni = tk.Entry(ventana)
        entry_dni.pack()
        tk.Label(ventana, text="Nuevo Sueldo Base:").pack(pady=5)
        entry_sueldo = tk.Entry(ventana)
        entry_sueldo.pack()
        def actualizar():
            try:
                dni = entry_dni.get().strip()
                nuevo = float(entry_sueldo.get())
                self.planilla_dao.actualizar_sueldo_base(dni, nuevo)
                messagebox.showinfo("Éxito", "Sueldo actualizado")
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        tk.Button(ventana, text="Actualizar", command=actualizar).pack(pady=10)

    def acerca_de(self):
        messagebox.showinfo("Acerca de", "Sistema de Gestión de Planilla\nDesarrollado para DB PostgreSQL")

    def cerrar_sesion(self):
        self.auth.logout()
        self.root.destroy()
        from vista.login import VentanaLogin
        login = VentanaLogin()
        login.run()

    def run(self):
        self.root.mainloop()