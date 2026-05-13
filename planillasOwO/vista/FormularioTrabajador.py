import tkinter as tk
from tkinter import ttk, messagebox

class FormularioTrabajadorView(tk.Toplevel):
    def __init__(self, controller, parent, trabajador=None):
        super().__init__(parent)
        self.controller = controller
        self.parent = parent
        self.trabajador = trabajador  # Si es None, es nuevo; si tiene datos, es edición
        
        self.title("Registrar Trabajador" if not trabajador else "Editar Trabajador")
        self.geometry("500x600")
        self.resizable(False, False)
        
        # Centrar ventana
        self.transient(parent)
        self.grab_set()
        
        # Cargar datos iniciales (sucursales y AFPs)
        self.datos_iniciales = self.controller.cargar_datos_iniciales()
        
        self.crear_widgets()
        
        if trabajador:
            self.cargar_datos_trabajador()
    
    def crear_widgets(self):
        # Frame principal con scroll
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Campos del formulario
        row = 0
        campos = [
            ("DNI (8 dígitos):", "dni"),
            ("Nombre:", "nombre"),
            ("Apellido Paterno:", "apellido_p"),
            ("Apellido Materno:", "apellido_m"),
            ("Cargo:", "cargo"),
            ("Tipo Trabajo:", "tipo_trabajo"),
            ("Sueldo Base:", "sueldo_base"),
            ("Asignación Familiar:", "asig_familiar")
        ]
        
        self.entries = {}
        
        for label, key in campos:
            tk.Label(scrollable_frame, text=label, font=("Arial", 10, "bold")).grid(
                row=row, column=0, sticky="w", padx=10, pady=5)
            
            if key == "tipo_trabajo":
                self.entries[key] = ttk.Combobox(scrollable_frame, values=["Remoto", "Presencial", "Hibrido"])
            else:
                self.entries[key] = tk.Entry(scrollable_frame, width=30)
            
            self.entries[key].grid(row=row, column=1, padx=10, pady=5)
            row += 1
        
        # Sucursal
        tk.Label(scrollable_frame, text="Sucursal:", font=("Arial", 10, "bold")).grid(
            row=row, column=0, sticky="w", padx=10, pady=5)
        self.sucursal_combo = ttk.Combobox(scrollable_frame, width=27)
        self.sucursal_combo.grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # AFP
        tk.Label(scrollable_frame, text="AFP:", font=("Arial", 10, "bold")).grid(
            row=row, column=0, sticky="w", padx=10, pady=5)
        self.afp_combo = ttk.Combobox(scrollable_frame, width=27)
        self.afp_combo.grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Cargar datos en combos
        if self.datos_iniciales:
            sucursales = self.datos_iniciales.get('sucursales', [])
            self.sucursal_combo['values'] = [f"{s['id']} - {s['nombre']}" for s in sucursales]
            
            afps = self.datos_iniciales.get('afps', [])
            self.afp_combo['values'] = [f"{a['codigo']} - {a['nombre']}" for a in afps]
        
        # Botones
        frame_botones = tk.Frame(scrollable_frame)
        frame_botones.grid(row=row, column=0, columnspan=2, pady=20)
        
        tk.Button(frame_botones, text="Guardar", bg="#4CAF50", fg="white", 
                 font=("Arial", 10, "bold"), command=self.guardar).pack(side="left", padx=10)
        
        tk.Button(frame_botones, text="Cancelar", bg="#f44336", fg="white", 
                 font=("Arial", 10, "bold"), command=self.destroy).pack(side="left", padx=10)
        
        # Empaquetar canvas y scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def cargar_datos_trabajador(self):
        """Carga datos del trabajador en edición"""
        self.entries['dni'].insert(0, self.trabajador.get('dni', ''))
        self.entries['dni'].config(state='disabled')  # No permitir cambiar DNI
        
        self.entries['nombre'].insert(0, self.trabajador.get('nombre', ''))
        self.entries['apellido_p'].insert(0, self.trabajador.get('apellido_p', ''))
        self.entries['apellido_m'].insert(0, self.trabajador.get('apellido_m', ''))
        self.entries['cargo'].insert(0, self.trabajador.get('cargo', ''))
        self.entries['tipo_trabajo'].set(self.trabajador.get('tipo_trabajo', ''))
        self.entries['sueldo_base'].insert(0, self.trabajador.get('sueldo_base', ''))
        self.entries['asig_familiar'].insert(0, self.trabajador.get('asig_familiar', '0'))
        
        # Seleccionar sucursal y AFP en combos
        sucursal_id = self.trabajador.get('sucursal_id')
        for item in self.sucursal_combo['values']:
            if str(sucursal_id) in item:
                self.sucursal_combo.set(item)
                break
        
        afp_id = self.trabajador.get('afp_id')
        for item in self.afp_combo['values']:
            if str(afp_id) in item:
                self.afp_combo.set(item)
                break
    
    def guardar(self):
        # Validaciones
        dni = self.entries['dni'].get()
        if len(dni) != 8 or not dni.isdigit():
            messagebox.showerror("El DNI debe tener 8 dígitos numéricos...")
            return
        
        sueldo_base = self.entries['sueldo_base'].get()
        try:
            sueldo_base = float(sueldo_base)
            if sueldo_base < 1025:
                messagebox.showerror("El sueldo base no puede ser menor a S/ 1025...")
                return
        except:
            messagebox.showerror("Sueldo base debe ser un número...")
            return
        
        # Extraer IDs de combos
        sucursal_seleccionada = self.sucursal_combo.get()
        if not sucursal_seleccionada:
            messagebox.showerror("Seleccione una sucursal")
            return
        sucursal_id = int(sucursal_seleccionada.split(' - ')[0])
        
        afp_seleccionada = self.afp_combo.get()
        if not afp_seleccionada:
            messagebox.showerror("ESeleccione una AFP")
            return
        afp_id = int(afp_seleccionada.split(' - ')[0])
        
        # Preparar datos
        datos = {
            'dni': dni,
            'nombre': self.entries['nombre'].get(),
            'apellido_p': self.entries['apellido_p'].get(),
            'apellido_m': self.entries['apellido_m'].get(),
            'cargo': self.entries['cargo'].get(),
            'tipo_trabajo': self.entries['tipo_trabajo'].get(),
            'sueldo_base': sueldo_base,
            'asig_familiar': float(self.entries['asig_familiar'].get() or 0),
            'sucursal_id': sucursal_id,
            'afp_id': afp_id
        }
        
        # Registrar o actualizar
        if self.trabajador:
            # TODO: Implementar actualización
            messagebox.showinfo("Info", "Función de edición en desarrollo")
        else:
            resultado = self.controller.registrar_trabajador(datos)
            if resultado and resultado.get('success'):
                messagebox.showinfo("Éxito", resultado.get('message'))
                self.parent.refrescar_lista()
                self.destroy()
            else:
                messagebox.showerror("Error", resultado.get('message', 'Error al registrar'))