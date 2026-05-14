# vista/formularioTrabajador.py
import tkinter as tk
from tkinter import ttk, messagebox

class FormularioTrabajador:
    def __init__(self, parent, trabajador_dao, afp_dao, sucursal_dao, modo="nuevo", trabajador=None):
        self.trabajador_dao = trabajador_dao
        self.afp_dao = afp_dao
        self.sucursal_dao = sucursal_dao
        self.modo = modo
        self.trabajador = trabajador

        self.ventana = tk.Toplevel(parent)
        self.ventana.title("Nuevo Trabajador" if modo=="nuevo" else "Editar Trabajador")
        self.ventana.geometry("500x600")
        self.ventana.resizable(False, False)

        self._crear_formulario()
        if modo == "editar" and trabajador:
            self._cargar_datos()

    def _crear_formulario(self):
        frame = ttk.Frame(self.ventana, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # Campos
        ttk.Label(frame, text="DNI (8 dígitos):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.dni_entry = ttk.Entry(frame, width=20)
        self.dni_entry.grid(row=0, column=1, pady=5)
        if self.modo == "editar":
            self.dni_entry.config(state='readonly')

        ttk.Label(frame, text="Nombres:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.nombre_entry = ttk.Entry(frame, width=30)
        self.nombre_entry.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Apellido Paterno:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.ap_p_entry = ttk.Entry(frame, width=30)
        self.ap_p_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Apellido Materno:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.ap_m_entry = ttk.Entry(frame, width=30)
        self.ap_m_entry.grid(row=3, column=1, pady=5)

        ttk.Label(frame, text="Cargo:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.cargo_entry = ttk.Entry(frame, width=30)
        self.cargo_entry.grid(row=4, column=1, pady=5)

        ttk.Label(frame, text="Tipo Trabajo:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.tipo_combo = ttk.Combobox(frame, values=["Remoto", "Presencial", "Hibrido"], width=27)
        self.tipo_combo.grid(row=5, column=1, pady=5)

        ttk.Label(frame, text="AFP:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.afp_combo = ttk.Combobox(frame, width=27)
        self.afp_combo.grid(row=6, column=1, pady=5)
        self._cargar_afps()

        ttk.Label(frame, text="Sucursal:").grid(row=7, column=0, sticky=tk.W, pady=5)
        self.sucursal_combo = ttk.Combobox(frame, width=27)
        self.sucursal_combo.grid(row=7, column=1, pady=5)
        self._cargar_sucursales()

        ttk.Label(frame, text="Sueldo Base:").grid(row=8, column=0, sticky=tk.W, pady=5)
        self.sueldo_entry = ttk.Entry(frame, width=20)
        self.sueldo_entry.grid(row=8, column=1, pady=5)

        ttk.Label(frame, text="Asignación Familiar:").grid(row=9, column=0, sticky=tk.W, pady=5)
        self.asig_entry = ttk.Entry(frame, width=20)
        self.asig_entry.grid(row=9, column=1, pady=5)
        self.asig_entry.insert(0, "0")

        # Botones
        btn_guardar = ttk.Button(frame, text="Guardar", command=self.guardar)
        btn_guardar.grid(row=10, column=0, pady=20)
        btn_cancelar = ttk.Button(frame, text="Cancelar", command=self.ventana.destroy)
        btn_cancelar.grid(row=10, column=1, pady=20)

    def _cargar_afps(self):
        afps = self.afp_dao.listar_todos()
        self.afp_combo['values'] = [f"{a.codigo} - {a.nombre}" for a in afps]
        if afps:
            self.afp_combo.current(0)

    def _cargar_sucursales(self):
        sucursales = self.sucursal_dao.listar_todas()
        self.sucursal_combo['values'] = [f"{s.id} - {s.nombre} ({s.ciudad})" for s in sucursales]
        if sucursales:
            self.sucursal_combo.current(0)

    def _cargar_datos(self):
        self.dni_entry.insert(0, self.trabajador.dni)
        self.nombre_entry.insert(0, self.trabajador.nombre)
        self.ap_p_entry.insert(0, self.trabajador.apellido_p)
        self.ap_m_entry.insert(0, self.trabajador.apellido_m)
        self.cargo_entry.insert(0, self.trabajador.cargo)
        self.tipo_combo.set(self.trabajador.tipo_trabajo or "Presencial")
        # Seleccionar AFP y sucursal
        for idx, val in enumerate(self.afp_combo['values']):
            if val.startswith(str(self.trabajador.afp_id)):
                self.afp_combo.current(idx)
                break
        for idx, val in enumerate(self.sucursal_combo['values']):
            if val.startswith(str(self.trabajador.sucursal_id)):
                self.sucursal_combo.current(idx)
                break

    def guardar(self):
        try:
            dni = self.dni_entry.get().strip()
            nombre = self.nombre_entry.get().strip()
            ap_p = self.ap_p_entry.get().strip()
            ap_m = self.ap_m_entry.get().strip()
            cargo = self.cargo_entry.get().strip()
            tipo_trabajo = self.tipo_combo.get()
            afp_seleccionado = self.afp_combo.get().split(" - ")[0]
            sucursal_seleccionado = self.sucursal_combo.get().split(" - ")[0]
            sueldo_base = float(self.sueldo_entry.get())
            asig_familiar = float(self.asig_entry.get())

            if self.modo == "nuevo":
                self.trabajador_dao.crear_completo(
                    dni, nombre, ap_p, ap_m, cargo, tipo_trabajo,
                    int(afp_seleccionado), sueldo_base, asig_familiar, int(sucursal_seleccionado)
                )
                messagebox.showinfo("Éxito", "Trabajador creado correctamente")
            else:
                # Editar: actualiza datos en trabajador (no sueldo)
                self.trabajador_dao.editar(
                    dni, cargo, tipo_trabajo, int(sucursal_seleccionado)
                )
                # Opcional: actualizar sueldo base si se desea
                # Se podría llamar a sp_actualizar_sueldo_base por separado
                messagebox.showinfo("Éxito", "Trabajador actualizado")
            self.ventana.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")