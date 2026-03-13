import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from Gestor_Pasajero import Pasajero, PasajeroDB
from Gestor_Vuelo import Vuelo, VueloDB
from Gestor_Reserva import Reserva, ReservaDB
from datetime import datetime, timedelta
import os

IDS = ("reserva", "vuelo", "pasajero")

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Reservas Aéreas - v2.0")
        self.root.geometry("1300x820")
        self.root.configure(bg="#f0f4f8")

        self.pasajero_db = PasajeroDB()
        self.vuelo_db = VueloDB()
        self.reserva_db = ReservaDB()

        self.crear_menu()
        self.crear_interfaz()
        self.refrescar_todo()
        
        self.bool = False

    # -------------------------
    # MENÚ
    # -------------------------
    def crear_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Archivo
        archivo = tk.Menu(menubar, tearoff=0)
        archivo.add_command(label="Limpiar todo", command=self.limpiar_todo)
        archivo.add_command(label="Actualizar todo", command=self.actualizar_datos)
        archivo.add_separator()
        archivo.add_command(label="Salir", command=self.root.quit)
        menubar.add_cascade(label="Archivo", menu=archivo)

        # Consultas
        consultas = tk.Menu(menubar, tearoff=0)

        pas_menu = tk.Menu(consultas, tearoff=0)
        pas_menu.add_command(label="Todos los pasajeros", command=self.mostrar_pasajeros)
        pas_menu.add_command(label="Pasajeros sin reserva", command=self.mostrar_pasajeros_sin_reserva)
        consultas.add_cascade(label="Pasajeros", menu=pas_menu)

        vue_menu = tk.Menu(consultas, tearoff=0)
        vue_menu.add_command(label="Todos los vuelos", command=self.mostrar_vuelos)
        vue_menu.add_command(label="Vuelos sin reservas", command=self.mostrar_vuelos_sin_reservas)
        vue_menu.add_command(label="Vuelos próximos (7 días)", command=self.mostrar_vuelos_proximos)
        consultas.add_cascade(label="Vuelos", menu=vue_menu)

        res_menu = tk.Menu(consultas, tearoff=0)
        res_menu.add_command(label="Todas las reservas", command=self.mostrar_reservas)
        res_menu.add_command(label="Reservas de hoy", command=self.mostrar_reservas_hoy)
        res_menu.add_separator()
        res_menu.add_command(label="Reservas por destino...", command=self.consulta_reservas_por_destino)
        res_menu.add_command(label="Reservas por fecha de vuelo...", command=self.consulta_reservas_por_fecha_vuelo)
        consultas.add_cascade(label="Reservas", menu=res_menu)

        menubar.add_cascade(label="Consultas", menu=consultas)

        # Mantenimiento (¡aquí está el cambio!)
        mant = tk.Menu(menubar, tearoff=0)

        # Submenú Agregar (con viñetas)
        agregar_menu = tk.Menu(mant, tearoff=0)
        agregar_menu.add_command(label="Agregar Pasajero", command=self.ventana_agregar_pasajero)
        agregar_menu.add_command(label="Agregar Vuelo", command=self.ventana_agregar_vuelo)
        mant.add_cascade(label="Agregar", menu=agregar_menu)

        # Submenú Modificar (con viñetas)
        modificar_menu = tk.Menu(mant, tearoff=0)
        modificar_menu.add_command(label="Modificar Pasajero", command=self.ventana_modificar_pasajero)
        modificar_menu.add_command(label="Modificar Vuelo", command=self.ventana_modificar_vuelo)
        modificar_menu.add_command(label="Modificar Reserva", command=self.ventana_modificar_reserva)
        mant.add_cascade(label="Modificar", menu=modificar_menu)

        # Submenú Eliminar (con viñetas)
        eliminar_menu = tk.Menu(mant, tearoff=0)
        eliminar_menu.add_command(label="Eliminar Pasajero...", command=self.eliminar_pasajero)
        eliminar_menu.add_command(label="Eliminar Vuelo...", command=self.eliminar_vuelo)
        mant.add_cascade(label="Eliminar", menu=eliminar_menu)

        menubar.add_cascade(label="Mantenimiento", menu=mant)

        # Ayuda
        ayuda = tk.Menu(menubar, tearoff=0)
        ayuda.add_command(label="Acerca de", command=lambda: messagebox.showinfo("Acerca de", "Sistema de Reservas Aéreas v2.0"))
        menubar.add_cascade(label="Ayuda", menu=ayuda)

    # -------------------------
    # INTERFAZ
    # -------------------------
    def crear_interfaz(self):
        titulo = tk.Label(self.root, text="Sistema de Reservas Aéreas", font=("Helvetica", 24, "bold"), bg="#1976d2", fg="white", pady=15)
        titulo.pack(fill=tk.X)

        filtros_frame = tk.Frame(self.root, padx=15, pady=10, bg="#f0f4f8")
        filtros_frame.pack(fill=tk.X)

        tk.Label(filtros_frame, text="Filtrar por destino:", font=("Helvetica", 11), bg="#f0f4f8").grid(row=0, column=0)
        self.combo_destinos = ttk.Combobox(filtros_frame, state="readonly", width=40)
        self.combo_destinos.grid(row=0, column=1, padx=10)

        tk.Button(filtros_frame, text="Aplicar", command=self.aplicar_filtros, bg="#4caf50", fg="white", font=("Helvetica", 11, "bold")).grid(row=0, column=2, padx=8)
        tk.Button(filtros_frame, text="Restablecer", command=self.refrescar_todo, bg="#ff9800", fg="white", font=("Helvetica", 11, "bold")).grid(row=0, column=3, padx=8)
        tk.Button(filtros_frame, text="Nueva Reserva", command=self.ventana_nueva_reserva, bg="#2196f3", fg="white", font=("Helvetica", 12, "bold"), width=15).grid(row=0, column=4, padx=20)
        tk.Button(filtros_frame, text="Buscar ID", command=self.ventana_buscar, bg="#9c27b0", fg="white", font=("Helvetica", 12, "bold"), width=12).grid(row=0, column=5, padx=8)
        tk.Button(filtros_frame, text="Editar", command=self.ventana_editar, bg="Purple", fg="white", font=("Helvetica", 12, "bold"), width=12).grid(row=0, column=6, padx=8)
        principal = tk.Frame(self.root, padx=15, pady=10)
        principal.pack(fill=tk.BOTH, expand=True)

        cols = ("id_pasajero","nombre","pasaporte","id_vuelo","destino","fecha_vuelo","id_reserva","fecha_reserva")
        self.tree = ttk.Treeview(principal, columns=cols, show="headings", height=22)
        encabezados = ["ID Pasajero","Nombre","Pasaporte","ID Vuelo","Destino","Fecha Vuelo","ID Reserva","Fecha Reserva"]
        anchos = [100, 200, 130, 90, 180, 120, 100, 120]
        for c, h, w in zip(cols, encabezados, anchos):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        vsb = ttk.Scrollbar(principal, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.LEFT, fill=tk.Y)

        bottom = tk.Frame(self.root, pady=12, bg="#f0f4f8")
        bottom.pack(fill=tk.X)
        tk.Button(bottom, text="Eliminar Reserva Seleccionada", command=self.eliminar_reserva_seleccionada,
                  bg="#f44336", fg="white", font=("Helvetica", 12, "bold"), width=28).pack()

    # -------------------------
    # REFRESCO Y DATOS
    # -------------------------
    def actualizar_datos(self):
        self.bool = False
        self.refrescar_todo()
        if self.bool:
            messagebox.showinfo("Datos", "Datos subidos correctamente")
        
    
    def refrescar_todo(self):
        self.refrescar_tabla_principal()
        self.refrescar_combobox_destinos()

    def obtener_reservas_completas(self):
        # Cargar reservas con chequeo de errores
        reservas, errores_reservas = self.reserva_db.obtener_todos()
        if errores_reservas:
            error_msg = "Errores en archivo de reservas:\n" + "\n".join(errores_reservas[:3])  # Limitar para no sobrecargar
            if len(errores_reservas) > 3:
                error_msg += f"\n... y {len(errores_reservas) - 3} más."
            messagebox.showerror("Error en Datos de Reservas", error_msg)
            self.bool = False  # Explícito, aunque ya es False
            return []  # Retorna vacío si hay errores
        
        # Similar para pasajeros
        pasajeros, errores_pasajeros = self.pasajero_db.obtener_todos()
        if errores_pasajeros:
            error_msg = "Errores en archivo de pasajeros:\n" + "\n".join(errores_pasajeros[:3])
            if len(errores_pasajeros) > 3:
                error_msg += f"\n... y {len(errores_pasajeros) - 3} más."
            messagebox.showerror("Error en Datos de Pasajeros", error_msg)
            self.bool = False
            return []  # Retorna vacío si hay errores
        
        # Similar para vuelos
        vuelos, errores_vuelos = self.vuelo_db.obtener_todos()
        if errores_vuelos:
            error_msg = "Errores en archivo de vuelos:\n" + "\n".join(errores_vuelos[:3])
            if len(errores_vuelos) > 3:
                error_msg += f"\n... y {len(errores_vuelos) - 3} más."
            messagebox.showerror("Error en Datos de Vuelos", error_msg)
            self.bool = False
            return []  # Retorna vacío si hay errores
        
        # Si todo OK, proceder como antes Y setear flag
        self.bool = True
        pasajeros_dict = {p.id_pasajero: p for p in pasajeros}
        vuelos_dict = {v.id_vuelo: v for v in vuelos}
        lista = []
        for r in reservas:
            p = pasajeros_dict.get(r.id_pasajero)
            v = vuelos_dict.get(r.id_vuelo)
            lista.append({
                "id_pasajero": r.id_pasajero,
                "nombre": p.nombre if p else "N/A",
                "pasaporte": p.pasaporte if p else "N/A",
                "id_vuelo": r.id_vuelo,
                "destino": v.destino if v else "N/A",
                "fecha_vuelo": v.fecha if v else "N/A",
                "id_reserva": r.id_reserva,
                "fecha_reserva": r.fecha_reserva
            })
        return lista

    def refrescar_tabla_principal(self, datos=None):
        for i in self.tree.get_children():
            self.tree.delete(i)
        datos = datos if datos is not None else self.obtener_reservas_completas()
        if not datos:
            return  # No setear bool aquí (ya se maneja en obtener_reservas_completas)
        
        # ORDENAR POR ID_PASAJERO ASCENDENTE
        datos_ordenados = sorted(datos, key=lambda x: x["id_pasajero"])
        
        for item in datos_ordenados:
            self.tree.insert("", tk.END, values=(
                item["id_pasajero"], item["nombre"], item["pasaporte"],
                item["id_vuelo"], item["destino"], item["fecha_vuelo"],
                item["id_reserva"], item["fecha_reserva"]
            ))
    def refrescar_combobox_destinos(self):
        vuelos, errores = self.vuelo_db.obtener_todos()
        if errores:
            error_msg = "Errores en archivo de vuelos:\n" + "\n".join(errores[:3])
            if len(errores) > 3:
                error_msg += f"\n... y {len(errores) - 3} más."
            messagebox.showerror("Error en Datos de Vuelos", error_msg)
            self.combo_destinos["values"] = ["Todos"]
            self.combo_destinos.set("Todos")
            return  # No setear bool aquí
        # No setear self.bool = True aquí (ya se maneja en obtener_reservas_completas, que chequea vuelos también)
        destinos = sorted({v.destino for v in vuelos})
        self.combo_destinos["values"] = ["Todos"] + destinos
        self.combo_destinos.set("Todos")

    def aplicar_filtros(self):
        destino = self.combo_destinos.get()
        datos = self.obtener_reservas_completas()
        if not datos:
            return
        if destino and destino != "Todos":
            datos = [d for d in datos if d["destino"] == destino]
        self.refrescar_tabla_principal(datos)

    # -------------------------
    # CONSULTAS - RESERVAS PURAS (solo campos originales)
    # -------------------------
    def mostrar_reservas(self):
        reservas, errores = self.reserva_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de reservas")
            return
        if not reservas:
            messagebox.showinfo("Reservas", "No hay reservas.")
            return

        vent = tk.Toplevel(self.root)
        vent.title("Todas las Reservas")
        vent.geometry("820x680")
        vent.configure(bg="#0c0c0c")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c",foreground="#e0e0e0", fieldbackground="#0c0c0c", borderwidth=0, rowheight=30)
        style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Dark.Treeview", background=[("selected", "#0078d4")], foreground=[("selected", "white")])

        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=("id_reserva", "id_vuelo", "id_pasajero", "fecha"), show="headings")
        tree.heading("id_reserva", text="ID Reserva")
        tree.heading("id_vuelo", text="ID Vuelo")
        tree.heading("id_pasajero", text="ID Pasajero")
        tree.heading("fecha", text="Fecha Reserva")
        
        for col in tree["columns"]:
            tree.column(col, width=190, anchor="center")

        for r in sorted(reservas, key=lambda x: x.id_reserva):
            tree.insert("", "end", values=(r.id_reserva, r.id_vuelo, r.id_pasajero, r.fecha_reserva))

        tree.pack(fill="both", expand=True, padx=20, pady=20)
        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    # -------------------------
    # OTRAS CONSULTAS (sin cambios)
    # -------------------------
    def mostrar_en_ventana(self, contenido, titulo="Resultado"):
        vent = tk.Toplevel(self.root)
        vent.title(titulo)
        vent.geometry("950x650")
        text = tk.Text(vent, font=("Consolas", 11), wrap=tk.NONE, bg="#1e1e1e", fg="#d4d4d4")
        text.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        text.insert(tk.END, contenido)
        text.config(state=tk.DISABLED)
        sy = tk.Scrollbar(vent, command=text.yview)
        sx = tk.Scrollbar(vent, orient=tk.HORIZONTAL, command=text.xview)
        sy.pack(side=tk.RIGHT, fill=tk.Y)
        sx.pack(side=tk.BOTTOM, fill=tk.X)
        text.config(yscrollcommand=sy.set, xscrollcommand=sx.set)

    def mostrar_pasajeros(self):
        pasajeros, errores = self.pasajero_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de pasajeros")
            return
        if not pasajeros:
            messagebox.showinfo("Pasajeros", "No hay pasajeros.")
            return

        vent = tk.Toplevel(self.root)
        vent.title("Todos los Pasajeros")
        vent.geometry("760x620")
        vent.configure(bg="#0c0c0c")

        # Treeview estilo 
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0",fieldbackground="#0c0c0c",borderwidth=0, rowheight=28)
        style.configure("Dark.Treeview.Heading",background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Dark.Treeview", background=[("selected", "#0078d4")], foreground=[("selected", "white")])
        style.map("Dark.Treeview.Heading", background=[("active", "#2d2d2d")])

        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=("id", "nombre", "pasaporte"), show="headings")
        tree.heading("id", text="ID Pasajero")
        tree.heading("nombre", text="Nombre")
        tree.heading("pasaporte", text="Pasaporte")
        tree.column("id", width=150, anchor="center")
        tree.column("nombre", width=380, anchor="w")
        tree.column("pasaporte", width=200, anchor="center")

        for p in sorted(pasajeros, key=lambda x: x.id_pasajero):
            tree.insert("", "end", values=(p.id_pasajero, p.nombre, p.pasaporte))

        tree.pack(fill="both", expand=True, padx=20, pady=20)

        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def mostrar_vuelos(self):
        vuelos, errores = self.vuelo_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de vuelos")
            return
        if not vuelos:
            messagebox.showinfo("Vuelos", "No hay vuelos.")
            return

        vent = tk.Toplevel(self.root)
        vent.title("Todos los Vuelos")
        vent.geometry("780x620")
        vent.configure(bg="#0c0c0c")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0", fieldbackground="#0c0c0c", borderwidth=0, rowheight=28)
        style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff",font=("Segoe UI", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", "#0078d4")],foreground=[("selected", "white")])

        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=("id", "destino", "fecha"), show="headings")
        tree.heading("id", text="ID Vuelo")
        tree.heading("destino", text="Destino")
        tree.heading("fecha", text="Fecha Vuelo")
        tree.column("id", width=150, anchor="center")
        tree.column("destino", width=430, anchor="w")
        tree.column("fecha", width=160, anchor="center")

        for v in sorted(vuelos, key=lambda x: x.fecha):
            tree.insert("", "end", values=(v.id_vuelo, v.destino, v.fecha))

        tree.pack(fill="both", expand=True, padx=20, pady=20)
        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def mostrar_pasajeros_sin_reserva(self):
        reservas, _ = self.reserva_db.obtener_todos()
        pasajeros, errores = self.pasajero_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de pasajeros")
            return

        ids_con_reserva = {r.id_pasajero for r in reservas}
        sin_reserva = [p for p in pasajeros if p.id_pasajero not in ids_con_reserva]

        if not sin_reserva:
            messagebox.showinfo("Info", "Todos los pasajeros tienen reserva.")
            return

        vent = tk.Toplevel(self.root)
        vent.title("Pasajeros sin Reserva")
        vent.geometry("760x620")
        vent.configure(bg="#0c0c0c")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0", fieldbackground="#0c0c0c", rowheight=30, borderwidth=0)
        style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", "#0078d4")])

        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=("id", "nombre", "pasaporte"), show="headings")
        tree.heading("id", text="ID Pasajero")
        tree.heading("nombre", text="Nombre")
        tree.heading("pasaporte", text="Pasaporte")
        tree.column("id", width=150, anchor="center")
        tree.column("nombre", width=380, anchor="w")
        tree.column("pasaporte", width=200, anchor="center")

        for p in sorted(sin_reserva, key=lambda x: x.id_pasajero):
            tree.insert("", "end", values=(p.id_pasajero, p.nombre, p.pasaporte))

        tree.pack(fill="both", expand=True, padx=20, pady=20)
        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def mostrar_vuelos_sin_reservas(self):
        reservas, _ = self.reserva_db.obtener_todos()
        vuelos, errores = self.vuelo_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de vuelos")
            return

        ids_con_reserva = {r.id_vuelo for r in reservas}
        sin_reserva = [v for v in vuelos if v.id_vuelo not in ids_con_reserva]

        if not sin_reserva:
            messagebox.showinfo("Info", "Todos los vuelos tienen al menos una reserva.")
            return

        vent = tk.Toplevel(self.root)
        vent.title("Vuelos sin Reservas")
        vent.geometry("780x620")
        vent.configure(bg="#0c0c0c")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0", fieldbackground="#0c0c0c", rowheight=30, borderwidth=0)
        style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", "#0078d4")])

        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=("id", "destino", "fecha"), show="headings")
        tree.heading("id", text="ID Vuelo")
        tree.heading("destino", text="Destino")
        tree.heading("fecha", text="Fecha Vuelo")
        tree.column("id", width=150, anchor="center")
        tree.column("destino", width=430, anchor="w")
        tree.column("fecha", width=160, anchor="center")

        for v in sorted(sin_reserva, key=lambda x: x.fecha):
            tree.insert("", "end", values=(v.id_vuelo, v.destino, v.fecha))

        tree.pack(fill="both", expand=True, padx=20, pady=20)
        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def mostrar_vuelos_proximos(self):
        vuelos, errores = self.vuelo_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de vuelos")
            return

        hoy = datetime.now().date()
        limite = hoy + timedelta(days=7)
        proximos = [v for v in vuelos if hoy <= datetime.strptime(v.fecha, "%Y-%m-%d").date() <= limite]

        if not proximos:
            messagebox.showinfo("Vuelos", "No hay vuelos en los próximos 7 días.")
            return

        vent = tk.Toplevel(self.root)
        vent.title(f"Vuelos Próximos (hasta {limite})")
        vent.geometry("780x620")
        vent.configure(bg="#0c0c0c")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0", fieldbackground="#0c0c0c", rowheight=30, borderwidth=0)
        style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", "#0078d4")])

        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=("id", "destino", "fecha"), show="headings")
        tree.heading("id", text="ID Vuelo")
        tree.heading("destino", text="Destino")
        tree.heading("fecha", text="Fecha Vuelo")
        tree.column("id", width=150, anchor="center")
        tree.column("destino", width=430, anchor="w")
        tree.column("fecha", width=160, anchor="center")

        for v in sorted(proximos, key=lambda x: x.fecha):
            tree.insert("", "end", values=(v.id_vuelo, v.destino, v.fecha))

        tree.pack(fill="both", expand=True, padx=20, pady=20)
        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def mostrar_reservas_hoy(self):
        datos = self.obtener_reservas_completas()
        if not datos:
            return
        hoy = datetime.now().strftime("%Y-%m-%d")
        hoy_reservas = [r for r in datos if r["fecha_reserva"] == hoy]

        if not hoy_reservas:
            messagebox.showinfo("Hoy", f"No hay reservas para hoy ({hoy})")
            return

        vent = tk.Toplevel(self.root)
        vent.title(f"Reservas del Día - {hoy}")
        vent.geometry("1000x650")
        vent.configure(bg="#0c0c0c")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0", fieldbackground="#0c0c0c", rowheight=30, borderwidth=0)
        style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", "#0078d4")])

        cols = ("id_reserva","id_pasajero", "nombre", "pasaporte", "vuelo", "destino", "fecha_vuelo")
        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=cols, show="headings")
        encabezados = ["ID Reserva","ID Pasajero", "Nombre", "Pasaporte", "ID Vuelo", "Destino", "Fecha Vuelo"]
        anchos = [130, 125, 150, 120, 130, 140,140]
        for c, h, w in zip(cols, encabezados, anchos):
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="center" if c != "pasajero" and c != "destino" else "w")

        for r in sorted(hoy_reservas, key=lambda x: x["id_reserva"]):
            tree.insert("", "end", values= (r["id_reserva"],r["id_pasajero"], r["nombre"], r["pasaporte"], r["id_vuelo"], r["destino"], r["fecha_vuelo"]))

        tree.pack(fill="both", expand=True, padx=20, pady=20)
        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

    def consulta_reservas_por_destino(self):
    
        vuelos, errores = self.vuelo_db.obtener_todos()
        if errores or not vuelos:
            messagebox.showinfo("Info", "No hay vuelos registrados o hay errores en los datos.")
            return

        destinos = sorted({v.destino.strip() for v in vuelos if v.destino.strip()})
        if not destinos:
            messagebox.showinfo("Info", "No hay destinos registrados.")
            return
        
        # Ventana de selección
        
        vent = tk.Toplevel(self.root)
        vent.title("Consultar Reservas por Destino")
        vent.geometry("460x160")
        vent.resizable(False, False)
        vent.configure(bg="#1e1e1e")
        vent.grab_set()

        tk.Label(vent, text="Seleccione el destino:", bg="#1e1e1e", fg="#e0e0e0", font=("Helvetica", 12)).pack(pady=20)

        combo = ttk.Combobox(vent, values=destinos, state="readonly", font=("Helvetica", 11), width=50)
        combo.pack(pady=8)
        if destinos:
            combo.set(destinos[0])

        def buscar():
            destino = combo.get().strip()
            vent.destroy()

            datos = self.obtener_reservas_completas()
            filtrados = [d for d in datos if d["destino"].strip().lower() == destino.lower()]

            if not filtrados:
                messagebox.showinfo("Sin resultados", f"No hay reservas a:\n{destino}")
                return

            # -----------------------------
            # Ventana de resultados
            # -----------------------------
            vent_res = tk.Toplevel(self.root)
            vent_res.title(f"Reservas → {destino.upper()}")
            vent_res.geometry("1250x720")
            vent_res.configure(bg="#0c0c0c")

            style = ttk.Style()
            style.theme_use("clam")
            style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0", fieldbackground="#0c0c0c", rowheight=34)
            style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 11, "bold"))
            style.map("Dark.Treeview", background=[("selected", "#0078d4")])

            # ORDEN DE COLUMNAS: ID Reserva al FINAL (lado izquierdo)
            cols = ("id_pasajero", "nombre", "pasaporte", "id_vuelo", "fecha_vuelo", "id_reserva", "fecha_reserva")
            encabezados = ["ID Pasajero", "Nombre", "Pasaporte", "ID Vuelo", "Fecha Vuelo", "ID Reserva", "Fecha Reserva"]
            anchos     = [120,130,160,120,140,140,130]

            tree = ttk.Treeview(vent_res, style="Dark.Treeview", columns=cols, show="headings")
            
            for col, texto, ancho in zip(cols, encabezados, anchos):
                anchor = "w" if col in ("nombre", "pasaporte") else "center"
                tree.heading(col, text=texto)
                tree.column(col, width=ancho, anchor=anchor)

            # Insertar datos
            for r in sorted(filtrados, key=lambda x: x["fecha_vuelo"], reverse=True):
                tree.insert("", "end", values=(
                    r["id_pasajero"],
                    r["nombre"],
                    r["pasaporte"],
                    r["id_vuelo"],
                    r["fecha_vuelo"],
                    r["id_reserva"],
                    r["fecha_reserva"] # ← ID Reserva al final (lado izquierdo)
                ))

            tree.pack(fill="both", expand=True, padx=20, pady=20)
            
            scrollbar = ttk.Scrollbar(vent_res, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")

            # Total de reservas
            tk.Label(vent_res, text=f"{len(filtrados)} reserva(s) encontrada(s) → {destino.upper()}",bg="#0c0c0c", fg="#4caf50", font=("Helvetica", 13, "bold")).pack(pady=10)

        # Botón buscar
        btn = tk.Button(vent, text="Buscar Reservas", command=buscar, font=("Helvetica", 11, "bold"), width=20, height=2, relief="flat", bd=1, highlightthickness=0, bg="#333333", fg="#ffffff", activebackground="#555555")
        btn.pack(pady=10)
        vent.bind('<Return>', lambda e: buscar())

    def consulta_reservas_por_fecha_vuelo(self):
        fecha = simpledialog.askstring("Fecha de Vuelo", "Formato: YYYY-MM-DD")
        if not fecha or len(fecha) != 10:
            return
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except:
            messagebox.showerror("Error", "Fecha inválida")
            return

        datos = self.obtener_reservas_completas()
        filtrados = [d for d in datos if d["fecha_vuelo"] == fecha]

        if not filtrados:
            messagebox.showinfo("Resultado", f"No hay reservas para el {fecha}")
            return

        vent = tk.Toplevel(self.root)
        vent.title(f"Reservas el {fecha}")
        vent.geometry("1000x650")
        vent.configure(bg="#0c0c0c")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.Treeview", background="#0c0c0c", foreground="#e0e0e0", fieldbackground="#0c0c0c", rowheight=30, borderwidth=0)
        style.configure("Dark.Treeview.Heading", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("Dark.Treeview", background=[("selected", "#0078d4")])

        cols = ("id_reserva", "pasajero", "pasaporte", "id_vuelo", "destino", "fecha_reserva")
        tree = ttk.Treeview(vent, style="Dark.Treeview", columns=cols, show="headings")
        encabezados = ["ID Reserva", "Pasajero", "Pasaporte", "ID Vuelo", "Destino", "Fecha Reserva"]
        anchos = [130, 280, 150, 120, 250, 140]
        for c, h, w in zip(cols, encabezados, anchos):
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="center" if c != "pasajero" and c != "destino" else "w")

        for r in sorted(filtrados, key=lambda x: x["nombre"]):
            tree.insert("", "end", values=(
                r["id_reserva"], r["nombre"], r["pasaporte"],
                r["id_vuelo"], r["destino"], r["fecha_reserva"]
            ))

        tree.pack(fill="both", expand=True, padx=20, pady=20)
        scrollbar = ttk.Scrollbar(vent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        
    def ventana_agregar_pasajero(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Agregar pasajero")
        ventana.geometry("400x150")

        ventana.columnconfigure(1, weight=1)

        # ID Pasajero
        tk.Label(ventana, text="ID Pasajero:").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        e_id = tk.Entry(ventana, width=30)
        e_id.grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        # Nombre
        tk.Label(ventana, text="Nombre:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        e_nom = tk.Entry(ventana, width=30)
        e_nom.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        # Pasaporte
        tk.Label(ventana, text="Pasaporte:").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        e_pas = tk.Entry(ventana, width=30)
        e_pas.grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        def guardar():
            id_str = e_id.get().strip()
            nom = e_nom.get().strip()
            pas = e_pas.get().strip()
            if not id_str or not nom or not pas:
                messagebox.showerror("Error", "Complete todos los campos")
                return
            try:
                id_p = int(id_str)
            except ValueError:
                messagebox.showerror("Error", "ID debe ser numérico")
                return
            
            # Verificar duplicado usando el método del gestor (más eficiente)
            if self.pasajero_db.existe_id(id_p):
                messagebox.showerror("Error", f"El ID de pasajero {id_p} ya existe en la base de datos")
                return
            
            pasajero = Pasajero(id_p, nom, pas)
            try:
                self.pasajero_db.guardar(pasajero)
            except ValueError as ex:
                messagebox.showerror("Error", str(ex))
                return
            messagebox.showinfo("Éxito", f"Pasajero {id_p} agregado correctamente")
            ventana.destroy()
            self.refrescar_todo()
        
        tk.Button(ventana, text="Guardar datos", command=guardar).grid(row=3, column=0, columnspan=2, pady=10)

    def eliminar_pasajero(self):
        id_str = simpledialog.askstring("Eliminar", "ID del pasajero:")
        if not id_str or not id_str.isdigit(): return
        id_sel = int(id_str)
        if not messagebox.askyesno("Confirmar", f"¿Eliminar pasajero {id_sel} y sus reservas?"): return
        pasajeros, _ = self.pasajero_db.obtener_todos()
        self.pasajero_db.sobrescribir_todos([p for p in pasajeros if p.id_pasajero != id_sel])
        reservas, _ = self.reserva_db.obtener_todos()
        self.reserva_db.sobrescribir_todos([r for r in reservas if r.id_pasajero != id_sel])
        self.refrescar_todo()
        messagebox.showinfo('Eliminar', 'Datos eliminados correctamente')

    def ventana_agregar_vuelo(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Agregar destino")
        ventana.geometry("450x200")  # Ligeramente más ancho para acomodar fecha
        ventana.resizable(False, False)  # Evita resize para mantener alineación fija

        # Configurar columnas principales (expansión solo en columna 1 para entradas grandes)
        ventana.columnconfigure(1, weight=1)

        # ID Destino
        tk.Label(ventana, text="Id Vuelo:").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        e_id_des = tk.Entry(ventana, width=30)
        e_id_des.grid(row=0, column=1, sticky="ew", padx=10, pady=5)  # Removí columnspan para simplicidad

        # Nombre de destino
        tk.Label(ventana, text="Nombre de destino:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        e_nom_des = tk.Entry(ventana, width=30)
        e_nom_des.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        # Frame separado para fecha (aisla el grid y alinea internamente)
        fecha_frame = tk.Frame(ventana)
        fecha_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=5)
        fecha_frame.columnconfigure(1, weight=1)  # Expansión en el frame para el label principal si es necesario

        tk.Label(fecha_frame, text="Fecha de vuelo (YYYY-MM-DD):").grid(row=0, column=0, sticky="w")

        # Año (columna 1 en frame, con expansión mínima)
        e_fech_año = tk.Entry(fecha_frame, width=5)
        tk.Label(fecha_frame, text="Año (YYYY):").grid(row=1, column=0, sticky="w")
        e_fech_año.grid(row=1, column=1, sticky="w", padx=(0, 2), pady=2)
        e_fech_año.bind('<KeyRelease>', lambda e: limit_length(e_fech_año, 4))

        # Mes
        tk.Label(fecha_frame, text="Mes (MM):").grid(row=2, column=0, sticky="w")
        e_fech_mes = tk.Entry(fecha_frame, width=3)
        e_fech_mes.grid(row=2, column=1, sticky="w", padx=(0, 2), pady=2)
        e_fech_mes.bind('<KeyRelease>', lambda e: limit_length(e_fech_mes, 2))

        # Día
        tk.Label(fecha_frame, text="Dia (DD):").grid(row=3, column=0, sticky="w")
        e_fech_dia = tk.Entry(fecha_frame, width=3)
        e_fech_dia.grid(row=3, column=1, sticky="w", padx=(0, 10), pady=2)  # padx final para padding
        e_fech_dia.bind('<KeyRelease>', lambda e: limit_length(e_fech_dia, 2))

        # Configurar columnas del frame para no expandir las de fecha (weight=0 implícito)
        for col in range(2, 6):  # Columnas 2-5 fijas
            fecha_frame.columnconfigure(col, weight=0)

        def limit_length(entry, max_length):
            """Función helper para limitar la longitud máxima de una Entry"""
            if len(entry.get()) > max_length:
                entry.delete(max_length, tk.END)

        def guardar_destino():
            id_str = e_id_des.get().strip()
            des = e_nom_des.get().strip()
            año_str = e_fech_año.get().strip()
            mes_str = e_fech_mes.get().strip().zfill(2)
            dia_str = e_fech_dia.get().strip().zfill(2)
            fecha = f"{año_str}-{mes_str}-{dia_str}"
            
            if not id_str or not des or not año_str or not mes_str or not dia_str:
                messagebox.showerror("Error", "Complete todos los campos de fecha")
                return
            try:
                id_v = int(id_str)
            except ValueError:
                messagebox.showerror("Error", "ID debe ser numérico")
                return
            try:
                mes_int = int(mes_str)
                dia_int = int(dia_str)
                if not (1 <= mes_int <= 12) or not (1 <= dia_int <= 31):
                    raise ValueError("Mes debe ser 01-12 y día 01-31")
                fecha_vuelo_dt = datetime.strptime(fecha, "%Y-%m-%d")
            except ValueError as ve:
                messagebox.showerror("Error", f"Fecha inválida: {str(ve)}")
                return
            
            # Verificar que la fecha de vuelo no sea anterior a la fecha actual
            hoy = datetime.now().date()
            if fecha_vuelo_dt.date() < hoy:
                messagebox.showerror(
                    "Fecha inválida",
                    f"La fecha de vuelo no puede ser anterior a la fecha actual.\n"
                    f"Fecha ingresada: {fecha}\n"
                    f"Hoy es: {hoy}"
                )
                return
            
            # Verificar duplicado usando el método del gestor (más eficiente)
            if self.vuelo_db.existe_id(id_v):
                messagebox.showerror("Error", f"El ID de destino {id_v} ya existe en la base de datos")
                return
            
            vuelo = Vuelo(id_v, des, fecha)
            try:
                self.vuelo_db.guardar(vuelo)  # Ya verifica internamente, pero capturamos por si acaso
            except ValueError as ex:
                messagebox.showerror("Error", str(ex))
                return
            messagebox.showinfo("Éxito", f"Destino (Vuelo) {id_v} agregado correctamente")
            ventana.destroy()
            self.refrescar_todo()
        
        tk.Button(ventana, text="Guardar destino", command=guardar_destino).grid(row=3, column=0, columnspan=2, pady=10)

    def eliminar_vuelo(self):
        id_str = simpledialog.askstring("Eliminar", "ID del vuelo:")
        if not id_str or not id_str.isdigit(): return
        id_sel = int(id_str)
        if not messagebox.askyesno("Confirmar", f"¿Eliminar vuelo {id_sel} y sus reservas?"): return
        vuelos, _ = self.vuelo_db.obtener_todos()
        self.vuelo_db.sobrescribir_todos([v for v in vuelos if v.id_vuelo != id_sel])
        reservas, _ = self.reserva_db.obtener_todos()
        self.reserva_db.sobrescribir_todos([r for r in reservas if r.id_vuelo != id_sel])
        self.refrescar_todo()
        messagebox.showinfo('Eliminar', 'Datos eliminados correctamente')

    def ventana_nueva_reserva(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Nueva Reserva")
        ventana.geometry("500x200") 
        ventana.resizable(False, False) 

        ventana.columnconfigure(1, weight=1)

        # ID Pasajero
        tk.Label(ventana, text="ID Pasajero:").grid(row=0, column=0, sticky="w", padx=10, pady=5)
        e_id_pasajero = tk.Entry(ventana, width=10)  # Ancho reducido para ID numérico
        e_id_pasajero.grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        # ID Reserva
        tk.Label(ventana, text="ID Reserva:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        e_id_reserva = tk.Entry(ventana, width=10)
        e_id_reserva.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        # Vuelo (combobox)
        tk.Label(ventana, text="Vuelo (seleccione id - destino):").grid(row=2, column=0, sticky="w", padx=10, pady=5)
        vuelos, errores = self.vuelo_db.obtener_todos()
        if errores:
            error_msg = "Errores en archivo de vuelos:\n" + "\n".join(errores[:3])
            if len(errores) > 3:
                error_msg += f"\n... y {len(errores) - 3} más."
            messagebox.showerror("Error en Datos de Vuelos", error_msg)
            return
        lista = [f"{v.id_vuelo} - {v.destino} ({v.fecha})" for v in vuelos]
        cb_vuelos = ttk.Combobox(ventana, values=lista, width=35, state="readonly")  # state="readonly" para evitar edits inválidos
        cb_vuelos.grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        def guardar():
            id_p_str = e_id_pasajero.get().strip()
            id_r_str = e_id_reserva.get().strip()
            vuelo_sel = cb_vuelos.get().strip()
            if not id_p_str or not id_r_str or not vuelo_sel:
                messagebox.showerror("Error", "Complete todos los campos")
                return
            try:
                id_pasajero = int(id_p_str)
                id_reserva = int(id_r_str)
            except ValueError:
                messagebox.showerror("Error", "IDs deben ser numéricos")
                return
            
            # Verificar que el pasajero existe
            if not self.pasajero_db.existe_id(id_pasajero):
                messagebox.showerror("Error", f"Pasajero con ID {id_pasajero} no existe en la base de datos")
                return
            
            # Verificar que el ID de reserva no existe (no duplicado)
            if self.reserva_db.existe_id(id_reserva):
                messagebox.showerror("Error", f"El ID de reserva {id_reserva} ya existe en la base de datos")
                return
            
            try:
                id_vuelo = int(vuelo_sel.split(" - ")[0].strip())
            except Exception:
                messagebox.showerror("Error", "Formato de vuelo inválido")
                return
            
            # Verificar que el vuelo existe
            if not self.vuelo_db.existe_id(id_vuelo):
                messagebox.showerror("Error", "Vuelo no encontrado en la base de datos")
                return
            
            # Obtener detalles del vuelo
            vuelo_obj = next((v for v in vuelos if v.id_vuelo == id_vuelo), None)
            if not vuelo_obj:
                messagebox.showerror("Error", "Vuelo no encontrado")
                return

            # Validar fecha de vuelo no pasada
            try:
                fecha_vuelo_dt = datetime.strptime(vuelo_obj.fecha, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Fecha del vuelo corrupta")
                return

            hoy = datetime.now().date()
            if fecha_vuelo_dt.date() < hoy:
                messagebox.showerror(
                    "Fecha inválida",
                    f"No se puede reservar un vuelo que ya pasó.\n"
                    f"Fecha del vuelo: {vuelo_obj.fecha}\n"
                    f"Hoy es: {hoy}"
                )
                return
            
            # Crear y guardar reserva (usando IDs ingresados)
            fecha_res = datetime.now().strftime("%Y-%m-%d")
            reserva = Reserva(id_reserva, id_vuelo, id_pasajero, fecha_res)
            try:
                self.reserva_db.guardar(reserva)
            except ValueError as ex:
                messagebox.showerror("Error", str(ex))
                return
            
            messagebox.showinfo("Éxito", f"Reserva #{id_reserva} creada para pasajero {id_pasajero}")
            ventana.destroy()
            self.refrescar_todo()

        tk.Button(ventana, text="Guardar datos", command=guardar).grid(row=3, column=0, columnspan=2, pady=10)

    def eliminar_reserva_seleccionada(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione una reserva")
            return
        id_reserva = int(self.tree.item(sel[0])["values"][6])
        if messagebox.askyesno("Confirmar", f"¿Eliminar reserva #{id_reserva}?"):
            reservas, _ = self.reserva_db.obtener_todos()
            self.reserva_db.sobrescribir_todos([r for r in reservas if r.id_reserva != id_reserva])
            self.refrescar_todo()

    def limpiar_todo(self):
        if messagebox.askyesno("ATENCIÓN", "¡Se borrarán todos los datos!"):
            for db in (self.pasajero_db, self.vuelo_db, self.reserva_db):
                open(db.ARCHIVO, "w", encoding="utf-8").close()
            self.refrescar_todo()

    def ventana_buscar(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Búsqueda por ID")

        tk.Label(ventana, text="Seleccione el tipo de ID para consulta:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        tk.Label(ventana, text="Numero de ID:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        id_num = tk.Entry(ventana, width=5)
        id_num.grid(row=1, column=1, pady=4, sticky="w")
        
        
        cb_tipos = ttk.Combobox(ventana, values=IDS, state="readonly", width=20)
        cb_tipos.grid(row=0, column=1, padx=10, pady=10)
        cb_tipos.set("reserva")
        
        def buscar_ids():
            tipo = cb_tipos.get()
            id_buscado = id_num.get().strip()
            
            if not id_buscado.isdigit():
                messagebox.showerror('Error', 'El ID debe de contener solo numeros')
                return
            
            id_buscado = int(id_buscado)
            
            
             # ================================
             # BUSCAR SEGÚN TIPO SELECCIONADO
             # ================================
     
            # ---------- PASAJERO ----------
            if tipo == 'pasajero':
                pasajeros, errores = self.pasajero_db.obtener_todos()
                if errores:
                    error_msg = "Errores en archivo de pasajeros:\n" + "\n".join(errores[:3])
                    if len(errores) > 3:
                        error_msg += f"\n... y {len(errores) - 3} más."
                    messagebox.showerror("Error en Datos de Pasajeros", error_msg)
                    return
                for p in pasajeros:
                    if p.id_pasajero == id_buscado:
                        messagebox.showinfo(
                            "Pasajero Encontrado",
                            f"ID: {p.id_pasajero}\n"
                            f"Nombre: {p.nombre}\n"
                            f"Pasaporte: {p.pasaporte}\n"
                        )
                        return
                messagebox.showerror('No encotrado', f'No existe pasajero con este ID {id_buscado}.')
                return
                    
            # ---------- VUELO ----------
            elif tipo == 'vuelo':
                vuelos, errores = self.vuelo_db.obtener_todos()
                if errores:
                    error_msg = "Errores en archivo de vuelos:\n" + "\n".join(errores[:3])
                    if len(errores) > 3:
                        error_msg += f"\n... y {len(errores) - 3} más."
                    messagebox.showerror("Error en Datos de Vuelos", error_msg)
                    return
                for v in vuelos:
                    if v.id_vuelo == id_buscado:
                        messagebox.showinfo(
                            "Vuelo encontrado",
                            f"ID: {v.id_vuelo}\n"
                            f"Destino: {v.destino}\n"
                            f"Fecha: {v.fecha}"
                        )
                        return
                messagebox.showerror('No encontrado', f'No existe vuelo con este ID {id_buscado}.')
                return
            
            # ---------- RESERVA ----------
            elif tipo == 'reserva':
                reservas, errores = self.reserva_db.obtener_todos()
                if errores:
                    error_msg = "Errores en archivo de reservas:\n" + "\n".join(errores[:3])
                    if len(errores) > 3:
                        error_msg += f"\n... y {len(errores) - 3} más."
                    messagebox.showerror("Error en Datos de Reservas", error_msg)
                    return
                for r in reservas:
                    if r.id_reserva == id_buscado:
                        messagebox.showinfo(
                            "Reserva encontrada",
                        f"ID Reserva: {r.id_reserva}\n"
                        f"ID Pasajero: {r.id_pasajero}\n"
                        f"ID Vuelo: {r.id_vuelo}\n"
                        f"Fecha Reserva: {r.fecha_reserva}"
                        )
                        return
                messagebox.showerror('No encontado', f'No existe reserva con este ID {id_buscado}.')
                return
            
            else:
                messagebox.showerror("Error", "Tipo desconocido.")                    
                
        tk.Button(ventana, text="Buscar", command=buscar_ids).grid(row=2, column=0, columnspan=2, pady=10)

    def ventana_editar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror("Error", "Seleccione un registro en la tabla para editar.")
            return
        
        # Obtener los valores actuales del registro seleccionado
        valores = self.tree.item(sel[0])["values"]
        if not valores or len(valores) != 8:
            messagebox.showerror("Error", "Datos del registro incompletos.")
            return
        
        id_reserva_orig = int(valores[6])
        id_pasajero_orig = int(valores[0])
        id_vuelo_orig = int(valores[3])
        
        # Cargar listas actuales
        pasajeros, errores_pas = self.pasajero_db.obtener_todos()
        if errores_pas:
            messagebox.showerror("Error", "Errores en datos de pasajeros. No se puede editar.")
            return
        
        vuelos, errores_vue = self.vuelo_db.obtener_todos()
        if errores_vue:
            messagebox.showerror("Error", "Errores en datos de vuelos. No se puede editar.")
            return
        
        reservas, errores_res = self.reserva_db.obtener_todos()
        if errores_res:
            messagebox.showerror("Error", "Errores en datos de reservas. No se puede editar.")
            return
        
        # Encontrar objetos originales para valores iniciales (con fallback si no existen)
        reserva_orig = next((r for r in reservas if r.id_reserva == id_reserva_orig), None)
        pasajero_orig = next((p for p in pasajeros if p.id_pasajero == id_pasajero_orig), None)
        vuelo_orig = next((v for v in vuelos if v.id_vuelo == id_vuelo_orig), None)
        
        if not reserva_orig:
            messagebox.showerror("Error", "No se encontró la reserva original del registro.")
            return
        
        # Proceder incluso si pasajero_orig o vuelo_orig son None (para editar "huérfanos")
        # Usar valores del treeview como fallback
        
        # Crear ventana auxiliar
        ventana = tk.Toplevel(self.root)
        ventana.title("Editar Registro")
        ventana.geometry("500x600")
        ventana.configure(bg="#f0f4f8")
        ventana.resizable(False, False)
        
        # Frame principal para los campos
        frame_campos = tk.Frame(ventana, bg="#f0f4f8")
        frame_campos.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        
        # Diccionario para almacenar las entradas (entries) y botones
        entries = {}
        botones_editar = {}
        
        row = 0
        
        # Campo 1: ID Pasajero
        tk.Label(frame_campos, text="ID Pasajero:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_id_pas = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_id_pas.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_id_pas.config(state="normal")
        entry_id_pas.insert(0, str(id_pasajero_orig))
        entry_id_pas.config(state="disabled")
        entries['id_pasajero'] = entry_id_pas
        
        def crear_habilitar_edicion_pas(k='id_pasajero', e=entry_id_pas):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_pas = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                   command=crear_habilitar_edicion_pas())
        btn_editar_pas.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['id_pasajero'] = btn_editar_pas
        row += 1
        
        # Campo 2: Nombre
        tk.Label(frame_campos, text="Nombre:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_nombre = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_nombre.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_nombre.config(state="normal")
        # Fallback a valores del treeview si pasajero_orig es None
        nombre_inicial = pasajero_orig.nombre if pasajero_orig else (valores[1] if valores[1] != "N/A" else "")
        entry_nombre.insert(0, nombre_inicial)
        entry_nombre.config(state="disabled")
        entries['nombre'] = entry_nombre
        
        def crear_habilitar_edicion_nombre(k='nombre', e=entry_nombre):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_nombre = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                      command=crear_habilitar_edicion_nombre())
        btn_editar_nombre.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['nombre'] = btn_editar_nombre
        row += 1
        
        # Campo 3: Pasaporte
        tk.Label(frame_campos, text="Pasaporte:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_pasaporte = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_pasaporte.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_pasaporte.config(state="normal")
        # Fallback a valores del treeview si pasajero_orig es None
        pasaporte_inicial = pasajero_orig.pasaporte if pasajero_orig else (valores[2] if valores[2] != "N/A" else "")
        entry_pasaporte.insert(0, pasaporte_inicial)
        entry_pasaporte.config(state="disabled")
        entries['pasaporte'] = entry_pasaporte
        
        def crear_habilitar_edicion_pasaporte(k='pasaporte', e=entry_pasaporte):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_pasaporte = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                         command=crear_habilitar_edicion_pasaporte())
        btn_editar_pasaporte.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['pasaporte'] = btn_editar_pasaporte
        row += 1
        
        # Campo 4: Vuelo (ComboBox)
        tk.Label(frame_campos, text="Vuelo:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        
        # Preparar opciones para combo (siempre todos los vuelos disponibles)
        opciones_vuelos = [f"{v.id_vuelo}: {v.destino} - {v.fecha}" for v in vuelos]
        var_vuelo = tk.StringVar()
        combo_vuelo = ttk.Combobox(frame_campos, textvariable=var_vuelo, values=opciones_vuelos, state="readonly", width=35)
        combo_vuelo.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        
        # Seleccionar el actual solo si existe; de lo contrario, dejar vacío o primer disponible
        opcion_actual = next((opt for opt in opciones_vuelos if opt.startswith(f"{id_vuelo_orig}: ")), None)
        if opcion_actual:
            var_vuelo.set(opcion_actual)
        else:
            # Si no existe, setear vacío para indicar "huérfano" y forzar selección nueva
            var_vuelo.set("")
            # Opcional: setear primer disponible si quieres
            # if opciones_vuelos:
            #     var_vuelo.set(opciones_vuelos[0])
        
        # No botón editar para combo, es siempre editable
        tk.Label(frame_campos, text="Seleccionar", font=("Helvetica", 9), bg="#f0f4f8", fg="gray").grid(row=row, column=2, padx=5, pady=5)
        row += 1
        
        # Campo 5: ID Reserva
        tk.Label(frame_campos, text="ID Reserva:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_id_res = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_id_res.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_id_res.config(state="normal")
        entry_id_res.insert(0, str(id_reserva_orig))
        entry_id_res.config(state="disabled")
        entries['id_reserva'] = entry_id_res
        
        def crear_habilitar_edicion_res(k='id_reserva', e=entry_id_res):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_res = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                   command=crear_habilitar_edicion_res())
        btn_editar_res.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['id_reserva'] = btn_editar_res
        row += 1
        
        # Campo 6: Fecha Reserva
        tk.Label(frame_campos, text="Fecha Reserva:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_fecha_res = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_fecha_res.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_fecha_res.config(state="normal")
        # Fallback si reserva_orig es None (aunque ya verificamos que existe)
        fecha_res_inicial = reserva_orig.fecha_reserva if reserva_orig else (valores[7] if valores[7] != "N/A" else "")
        entry_fecha_res.insert(0, fecha_res_inicial)
        entry_fecha_res.config(state="disabled")
        entries['fecha_reserva'] = entry_fecha_res
        
        def crear_habilitar_edicion_fecha_res(k='fecha_reserva', e=entry_fecha_res):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_fecha_res = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                         command=crear_habilitar_edicion_fecha_res())
        btn_editar_fecha_res.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['fecha_reserva'] = btn_editar_fecha_res
        row += 1
        
        # Configurar peso de columnas para que la entry se expanda
        frame_campos.columnconfigure(1, weight=1)
        
        # Frame para botones
        frame_botones = tk.Frame(ventana, bg="#f0f4f8")
        frame_botones.pack(pady=20)
        
        def guardar_cambios():
            try:
                # Recolectar valores nuevos
                nuevo_id_pasajero_str = entries['id_pasajero'].get().strip()
                if not nuevo_id_pasajero_str.isdigit():
                    raise ValueError("ID de pasajero debe ser un número entero.")
                nuevo_id_pasajero = int(nuevo_id_pasajero_str)
                if nuevo_id_pasajero != id_pasajero_orig and self.pasajero_db.existe_id(nuevo_id_pasajero):
                    raise ValueError(f"El ID de pasajero {nuevo_id_pasajero} ya existe en la base de datos.")
                
                nombre = entries['nombre'].get().strip()
                if not nombre:
                    raise ValueError("El nombre no puede estar vacío.")
                
                pasaporte = entries['pasaporte'].get().strip()
                if not pasaporte:
                    raise ValueError("El pasaporte no puede estar vacío.")
                
                # Verificación de duplicado de nombre (usar nombre_orig de treeview)
                pasajeros_temp, _ = self.pasajero_db.obtener_todos()
                nombre_orig = valores[1]  # Nombre original del pasajero seleccionado (de treeview)
                if nombre != nombre_orig and any(p.nombre == nombre for p in pasajeros_temp if p.id_pasajero != id_pasajero_orig):
                    raise ValueError(f"El nombre '{nombre}' ya existe en la base de datos.")
                
                # Para vuelo: parsear del combo
                seleccion_vuelo = var_vuelo.get().strip()
                if not seleccion_vuelo:
                    raise ValueError("Debe seleccionar un vuelo.")
                parts = seleccion_vuelo.split(':')
                if len(parts) < 1:
                    raise ValueError("Formato de selección de vuelo inválido.")
                id_str = parts[0].strip()
                if not id_str.isdigit():
                    raise ValueError("Formato de selección de vuelo inválido.")
                nuevo_id_vuelo = int(id_str)
                if not self.vuelo_db.existe_id(nuevo_id_vuelo):
                    raise ValueError(f"El ID de vuelo {nuevo_id_vuelo} no existe en la base de datos.")
                
                nuevo_id_reserva_str = entries['id_reserva'].get().strip()
                if not nuevo_id_reserva_str.isdigit():
                    raise ValueError("ID de reserva debe ser un número entero.")
                nuevo_id_reserva = int(nuevo_id_reserva_str)
                if nuevo_id_reserva != id_reserva_orig and self.reserva_db.existe_id(nuevo_id_reserva):
                    raise ValueError(f"El ID de reserva {nuevo_id_reserva} ya existe en la base de datos.")
                
                fecha_reserva = entries['fecha_reserva'].get().strip()
                if len(fecha_reserva) != 10 or fecha_reserva.count('-') != 2 or not fecha_reserva.replace('-', '').isdigit():
                    raise ValueError("Formato de fecha de reserva inválido (debe ser YYYY-MM-DD).")
                
                # Recargar listas actualizadas para consistencia (después de validaciones)
                pasajeros, _ = self.pasajero_db.obtener_todos()
                reservas, _ = self.reserva_db.obtener_todos()
                
                # Actualizar pasajero
                if nuevo_id_pasajero == id_pasajero_orig:
                    # Actualizar existente
                    updated = False
                    for p in pasajeros:
                        if p.id_pasajero == nuevo_id_pasajero:
                            p.nombre = nombre
                            p.pasaporte = pasaporte
                            updated = True
                            break
                    if not updated:
                        # Si no se actualizó, crear uno nuevo si es huérfano
                        if pasajero_orig is None:
                            nuevo_pasajero = Pasajero(nuevo_id_pasajero, nombre, pasaporte)
                            pasajeros.append(nuevo_pasajero)
                        else:
                            raise ValueError("No se encontró el pasajero para actualizar.")
                else:
                    # Remover el registro original si existe y crear uno nuevo
                    if pasajero_orig:
                        pasajeros = [p for p in pasajeros if p.id_pasajero != id_pasajero_orig]
                    nuevo_pasajero = Pasajero(nuevo_id_pasajero, nombre, pasaporte)
                    pasajeros.append(nuevo_pasajero)
                self.pasajero_db.sobrescribir_todos(pasajeros)
                
                # Actualizar reserva
                if nuevo_id_reserva == id_reserva_orig:
                    # Actualizar existente
                    updated = False
                    for r in reservas:
                        if r.id_reserva == id_reserva_orig:
                            r.id_vuelo = nuevo_id_vuelo
                            r.id_pasajero = nuevo_id_pasajero
                            r.fecha_reserva = fecha_reserva
                            updated = True
                            break
                    if not updated:
                        raise ValueError("No se encontró la reserva para actualizar.")
                else:
                    # Remover la vieja y crear nueva
                    reservas = [r for r in reservas if r.id_reserva != id_reserva_orig]
                    nueva_reserva = Reserva(nuevo_id_reserva, nuevo_id_vuelo, nuevo_id_pasajero, fecha_reserva)
                    reservas.append(nueva_reserva)
                self.reserva_db.sobrescribir_todos(reservas)
                
                messagebox.showinfo("Éxito", "Cambios guardados correctamente en las bases de datos.")
                
            except ValueError as ve:
                messagebox.showerror("Error de Validación", str(ve))
                # Para errores de validación, mantener la ventana abierta (continuar editando)
                ventana.lift()
                ventana.focus_force()
                return
            except Exception as ex:
                messagebox.showerror("Error", f"Error inesperado al guardar: {str(ex)}")
                # Para errores inesperados, cerrar la ventana
                ventana.destroy()
                return
            
            # Si éxito, cerrar ventana y refrescar
            ventana.destroy()
            self.refrescar_todo()
        
        def cancelar():
            ventana.destroy()
        
        # Botón Guardar cambios
        tk.Button(frame_botones, text="Guardar cambios", command=guardar_cambios,
                  bg="#4caf50", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)
        
        # Botón Cancelar
        tk.Button(frame_botones, text="Cancelar", command=cancelar,
                  bg="#f44336", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)
    def ventana_modificar_pasajero(self):
        # Ventana para pedir ID
        ventana_id = tk.Toplevel(self.root)
        ventana_id.title("Modificar Pasajero")
        ventana_id.geometry("300x150")
        ventana_id.configure(bg="#f0f4f8")
        ventana_id.resizable(False, False)
        ventana_id.transient(self.root)
        ventana_id.grab_set()
        
        tk.Label(ventana_id, text="Ingrese el ID del pasajero a modificar:", font=("Helvetica", 12), bg="#f0f4f8").pack(pady=20)
        
        entry_id = tk.Entry(ventana_id, width=10, font=("Helvetica", 12))
        entry_id.pack(pady=10)
        
        def confirmar_id():
            id_str = entry_id.get().strip()
            if not id_str.isdigit():
                messagebox.showerror("Error", "El ID debe ser un número entero.")
                return
            id_pas = int(id_str)
            ventana_id.destroy()
            self._abrir_ventana_edicion_pasajero(id_pas)
        
        tk.Button(ventana_id, text="Confirmar", command=confirmar_id, bg="#4caf50", fg="white", font=("Helvetica", 12, "bold")).pack(pady=10)
        
        entry_id.bind("<Return>", lambda e: confirmar_id())
        entry_id.focus()
    
    def _abrir_ventana_edicion_pasajero(self, id_pasajero):
        # Verificar existencia
        pasajeros, errores = self.pasajero_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de pasajeros. No se puede modificar.")
            return
        pasajero_orig = next((p for p in pasajeros if p.id_pasajero == id_pasajero), None)
        if not pasajero_orig:
            messagebox.showerror("Error", f"No existe pasajero con ID {id_pasajero}.")
            return
        
        # Crear ventana auxiliar
        ventana = tk.Toplevel(self.root)
        ventana.title("Modificar Pasajero")
        ventana.geometry("400x400")
        ventana.configure(bg="#f0f4f8")
        ventana.resizable(False, False)
        
        # Frame principal para los campos
        frame_campos = tk.Frame(ventana, bg="#f0f4f8")
        frame_campos.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        
        # Diccionario para almacenar las entradas (entries) y botones
        entries = {}
        botones_editar = {}
        
        row = 0
        
        # Campo 1: ID Pasajero
        tk.Label(frame_campos, text="ID Pasajero:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_id_pas = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_id_pas.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_id_pas.config(state="normal")
        entry_id_pas.insert(0, str(pasajero_orig.id_pasajero))
        entry_id_pas.config(state="disabled")
        entries['id_pasajero'] = entry_id_pas
        
        def crear_habilitar_edicion_id(k='id_pasajero', e=entry_id_pas):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_id = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                  command=crear_habilitar_edicion_id())
        btn_editar_id.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['id_pasajero'] = btn_editar_id
        row += 1
        
        # Campo 2: Nombre
        tk.Label(frame_campos, text="Nombre:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_nombre = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_nombre.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_nombre.config(state="normal")
        entry_nombre.insert(0, pasajero_orig.nombre)
        entry_nombre.config(state="disabled")
        entries['nombre'] = entry_nombre
        
        def crear_habilitar_edicion_nombre(k='nombre', e=entry_nombre):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_nombre = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                      command=crear_habilitar_edicion_nombre())
        btn_editar_nombre.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['nombre'] = btn_editar_nombre
        row += 1
        
        # Campo 3: Pasaporte
        tk.Label(frame_campos, text="Pasaporte:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_pasaporte = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_pasaporte.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_pasaporte.config(state="normal")
        entry_pasaporte.insert(0, pasajero_orig.pasaporte)
        entry_pasaporte.config(state="disabled")
        entries['pasaporte'] = entry_pasaporte
        
        def crear_habilitar_edicion_pasaporte(k='pasaporte', e=entry_pasaporte):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_pasaporte = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                         command=crear_habilitar_edicion_pasaporte())
        btn_editar_pasaporte.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['pasaporte'] = btn_editar_pasaporte
        row += 1
        
        # Configurar peso de columnas para que la entry se expanda
        frame_campos.columnconfigure(1, weight=1)
        
        # Frame para botones de acción
        frame_botones = tk.Frame(ventana, bg="#f0f4f8")
        frame_botones.pack(pady=20)
        
        def guardar_cambios():
            try:
                # Recolectar valores nuevos
                nuevo_id_pasajero_str = entries['id_pasajero'].get().strip()
                if not nuevo_id_pasajero_str.isdigit():
                    raise ValueError("ID de pasajero debe ser un número entero.")
                nuevo_id_pasajero = int(nuevo_id_pasajero_str)
                old_id_pasajero = id_pasajero
                if nuevo_id_pasajero != old_id_pasajero:
                    if self.pasajero_db.existe_id(nuevo_id_pasajero):
                        raise ValueError(f"El ID de pasajero {nuevo_id_pasajero} ya existe en la base de datos.")
                    # Verificar que el viejo existe para copiar datos
                    if not self.pasajero_db.existe_id(old_id_pasajero):
                        raise ValueError(f"El ID de pasajero original {old_id_pasajero} no existe en la base de datos.")
                
                nombre = entries['nombre'].get().strip()
                if not nombre:
                    raise ValueError("El nombre no puede estar vacío.")
                
                pasaporte = entries['pasaporte'].get().strip()
                if not pasaporte:
                    raise ValueError("El pasaporte no puede estar vacío.")
                
                # Recargar listas actualizadas para consistencia
                pasajeros, _ = self.pasajero_db.obtener_todos()
                reservas, _ = self.reserva_db.obtener_todos()
                
                # Verificación de duplicado de nombre (excluyendo el ID original)
                if nombre != pasajero_orig.nombre and any(p.nombre == nombre for p in pasajeros if p.id_pasajero != old_id_pasajero):
                    raise ValueError(f"El nombre '{nombre}' ya existe en la base de datos.")
                
                # Si se cambia el ID de pasajero a uno nuevo, renombrar globalmente (copiar datos y actualizar todas las reservas)
                if nuevo_id_pasajero != old_id_pasajero:
                    # Encontrar y copiar datos del pasajero original
                    old_pasajero = next((p for p in pasajeros if p.id_pasajero == old_id_pasajero), None)
                    if old_pasajero:
                        # Remover el viejo pasajero
                        pasajeros = [p for p in pasajeros if p.id_pasajero != old_id_pasajero]
                        # Crear nuevo con datos actualizados (nombre y pasaporte editados)
                        nuevo_pasajero = Pasajero(nuevo_id_pasajero, nombre, pasaporte)
                        pasajeros.append(nuevo_pasajero)
                        self.pasajero_db.sobrescribir_todos(pasajeros)
                        # Actualizar TODAS las reservas que referencien el viejo ID al nuevo
                        for r in reservas:
                            if r.id_pasajero == old_id_pasajero:
                                r.id_pasajero = nuevo_id_pasajero
                        self.reserva_db.sobrescribir_todos(reservas)
                    else:
                        raise ValueError("No se encontró el pasajero original para migrar datos.")
                else:
                    # No se cambia ID, solo actualizar nombre y pasaporte en el existente
                    updated = False
                    for p in pasajeros:
                        if p.id_pasajero == nuevo_id_pasajero:
                            p.nombre = nombre
                            p.pasaporte = pasaporte
                            updated = True
                            break
                    if not updated:
                        raise ValueError("No se encontró el pasajero para actualizar.")
                    self.pasajero_db.sobrescribir_todos(pasajeros)
                
                messagebox.showinfo("Éxito", "Cambios guardados correctamente en la base de datos.")
                
            except ValueError as ve:
                messagebox.showerror("Error de Validación", str(ve))
                ventana.lift()
                ventana.focus_force()
                return
            except Exception as ex:
                messagebox.showerror("Error", f"Error inesperado al guardar: {str(ex)}")
                ventana.destroy()
                return
            
            # Si éxito, cerrar ventana y refrescar
            ventana.destroy()
            self.refrescar_todo()
        
        def cancelar():
            ventana.destroy()
        
        # Botón Guardar cambios
        tk.Button(frame_botones, text="Guardar cambios", command=guardar_cambios,
                  bg="#4caf50", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)
        
        # Botón Cancelar
        tk.Button(frame_botones, text="Cancelar", command=cancelar,
                  bg="#f44336", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)
    def ventana_modificar_vuelo(self):
        # Ventana para pedir ID
        ventana_id = tk.Toplevel(self.root)
        ventana_id.title("Modificar Vuelo")
        ventana_id.geometry("300x150")
        ventana_id.configure(bg="#f0f4f8")
        ventana_id.resizable(False, False)
        ventana_id.transient(self.root)
        ventana_id.grab_set()  # Modal
        
        tk.Label(ventana_id, text="Ingrese el ID del vuelo a modificar:", font=("Helvetica", 12), bg="#f0f4f8").pack(pady=20)
        
        entry_id = tk.Entry(ventana_id, width=10, font=("Helvetica", 12))
        entry_id.pack(pady=10)
        
        def confirmar_id():
            id_str = entry_id.get().strip()
            if not id_str.isdigit():
                messagebox.showerror("Error", "El ID debe ser un número entero.")
                return
            id_vue = int(id_str)
            ventana_id.destroy()
            self._abrir_ventana_edicion_vuelo(id_vue)
        
        tk.Button(ventana_id, text="Confirmar", command=confirmar_id, bg="#4caf50", fg="white", font=("Helvetica", 12, "bold")).pack(pady=10)
        
        # Bind Enter para confirmar
        entry_id.bind("<Return>", lambda e: confirmar_id())
        entry_id.focus()
    def _abrir_ventana_edicion_vuelo(self, id_vuelo):
            # Verificar existencia
            vuelos, errores = self.vuelo_db.obtener_todos()
            if errores:
                messagebox.showerror("Error", "Errores en datos de vuelos. No se puede modificar.")
                return
            vuelo_orig = next((v for v in vuelos if v.id_vuelo == id_vuelo), None)
            if not vuelo_orig:
                messagebox.showerror("Error", f"No existe vuelo con ID {id_vuelo}.")
                return
            
            # Crear ventana auxiliar
            ventana = tk.Toplevel(self.root)
            ventana.title("Modificar Vuelo")
            ventana.geometry("400x400")
            ventana.configure(bg="#f0f4f8")
            ventana.resizable(False, False)
            
            # Frame principal para los campos
            frame_campos = tk.Frame(ventana, bg="#f0f4f8")
            frame_campos.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
            
            # Diccionario para almacenar las entradas (entries) y botones
            entries = {}
            botones_editar = {}
            
            row = 0
            
            # Campo 1: ID Vuelo
            tk.Label(frame_campos, text="ID Vuelo:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
            entry_id_vue = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
            entry_id_vue.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
            entry_id_vue.config(state="normal")
            entry_id_vue.insert(0, str(vuelo_orig.id_vuelo))
            entry_id_vue.config(state="disabled")
            entries['id_vuelo'] = entry_id_vue
            
            def crear_habilitar_edicion_id(k='id_vuelo', e=entry_id_vue):
                def habilitar():
                    e.config(state="normal")
                    btn = botones_editar[k]
                    def bloquear():
                        e.config(state="disabled")
                        btn.config(text="Editar", command=habilitar)
                    btn.config(text="Bloquear", command=bloquear)
                return habilitar
            
            btn_editar_id = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                    command=crear_habilitar_edicion_id())
            btn_editar_id.grid(row=row, column=2, padx=5, pady=5)
            botones_editar['id_vuelo'] = btn_editar_id
            row += 1
            
            # Campo 2: Destino
            tk.Label(frame_campos, text="Destino:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
            entry_destino = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
            entry_destino.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
            entry_destino.config(state="normal")
            entry_destino.insert(0, vuelo_orig.destino)
            entry_destino.config(state="disabled")
            entries['destino'] = entry_destino
            
            def crear_habilitar_edicion_destino(k='destino', e=entry_destino):
                def habilitar():
                    e.config(state="normal")
                    btn = botones_editar[k]
                    def bloquear():
                        e.config(state="disabled")
                        btn.config(text="Editar", command=habilitar)
                    btn.config(text="Bloquear", command=bloquear)
                return habilitar
            
            btn_editar_destino = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                        command=crear_habilitar_edicion_destino())
            btn_editar_destino.grid(row=row, column=2, padx=5, pady=5)
            botones_editar['destino'] = btn_editar_destino
            row += 1
            
            # Campo 3: Fecha Vuelo
            tk.Label(frame_campos, text="Fecha Vuelo (YYYY-MM-DD):", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
            entry_fecha = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
            entry_fecha.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
            entry_fecha.config(state="normal")
            entry_fecha.insert(0, vuelo_orig.fecha)
            entry_fecha.config(state="disabled")
            entries['fecha_vuelo'] = entry_fecha
            
            def crear_habilitar_edicion_fecha(k='fecha_vuelo', e=entry_fecha):
                def habilitar():
                    e.config(state="normal")
                    btn = botones_editar[k]
                    def bloquear():
                        e.config(state="disabled")
                        btn.config(text="Editar", command=habilitar)
                    btn.config(text="Bloquear", command=bloquear)
                return habilitar
            
            btn_editar_fecha = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                        command=crear_habilitar_edicion_fecha())
            btn_editar_fecha.grid(row=row, column=2, padx=5, pady=5)
            botones_editar['fecha_vuelo'] = btn_editar_fecha
            row += 1
            
            # Configurar peso de columnas para que la entry se expanda
            frame_campos.columnconfigure(1, weight=1)
            
            # Frame para botones de acción
            frame_botones = tk.Frame(ventana, bg="#f0f4f8")
            frame_botones.pack(pady=20)
            
            def guardar_cambios():
                try:
                    # Recolectar valores nuevos
                    nuevo_id_vuelo_str = entries['id_vuelo'].get().strip()
                    if not nuevo_id_vuelo_str.isdigit():
                        raise ValueError("ID de vuelo debe ser un número entero.")
                    nuevo_id_vuelo = int(nuevo_id_vuelo_str)
                    old_id_vuelo = id_vuelo
                    if nuevo_id_vuelo != old_id_vuelo:
                        if self.vuelo_db.existe_id(nuevo_id_vuelo):
                            raise ValueError(f"El ID de vuelo {nuevo_id_vuelo} ya existe en la base de datos.")
                        # Verificar que el viejo existe para copiar datos
                        if not self.vuelo_db.existe_id(old_id_vuelo):
                            raise ValueError(f"El ID de vuelo original {old_id_vuelo} no existe en la base de datos.")
                    
                    destino = entries['destino'].get().strip()
                    if not destino:
                        raise ValueError("El destino no puede estar vacío.")
                    
                    fecha_vuelo = entries['fecha_vuelo'].get().strip()
                    if len(fecha_vuelo) != 10 or fecha_vuelo.count('-') != 2 or not fecha_vuelo.replace('-', '').isdigit():
                        raise ValueError("Formato de fecha de vuelo inválido (debe ser YYYY-MM-DD).")
                    
                    from datetime import datetime
                    hoy = datetime.now().date()
                    fecha_vuelo_date = datetime.strptime(fecha_vuelo, '%Y-%m-%d').date()
                    if fecha_vuelo_date < hoy:
                        raise ValueError(f"La fecha de vuelo no puede ser anterior a la fecha actual ({hoy}).")
                                    
                    # Verificación de duplicado de destino (excluyendo el ID original)
                    vuelos_temp, _ = self.vuelo_db.obtener_todos()
                    if destino != vuelo_orig.destino and any(v.destino == destino for v in vuelos_temp if v.id_vuelo != old_id_vuelo):
                        raise ValueError(f"El destino '{destino}' ya existe en la base de datos.")
                    
                    # Recargar listas actualizadas para consistencia
                    vuelos, _ = self.vuelo_db.obtener_todos()
                    reservas, _ = self.reserva_db.obtener_todos()
                    
                    # Si se cambia el ID de vuelo a uno nuevo, renombrar globalmente (copiar datos y actualizar todas las reservas)
                    if nuevo_id_vuelo != old_id_vuelo:
                        # Encontrar y copiar datos del vuelo original
                        old_vuelo = next((v for v in vuelos if v.id_vuelo == old_id_vuelo), None)
                        if old_vuelo:
                            # Remover el viejo vuelo
                            vuelos = [v for v in vuelos if v.id_vuelo != old_id_vuelo]
                            # Crear nuevo con datos actualizados (destino y fecha editados)
                            nuevo_vuelo = Vuelo(nuevo_id_vuelo, destino, fecha_vuelo)
                            vuelos.append(nuevo_vuelo)
                            self.vuelo_db.sobrescribir_todos(vuelos)
                            # Actualizar TODAS las reservas que referencien el viejo ID al nuevo
                            for r in reservas:
                                if r.id_vuelo == old_id_vuelo:
                                    r.id_vuelo = nuevo_id_vuelo
                            self.reserva_db.sobrescribir_todos(reservas)
                        else:
                            raise ValueError("No se encontró el vuelo original para migrar datos.")
                    else:
                        # No se cambia ID, solo actualizar destino y fecha en el existente
                        updated = False
                        for v in vuelos:
                            if v.id_vuelo == nuevo_id_vuelo:
                                v.destino = destino
                                v.fecha = fecha_vuelo
                                updated = True
                                break
                        if not updated:
                            raise ValueError("No se encontró el vuelo para actualizar.")
                        self.vuelo_db.sobrescribir_todos(vuelos)
                    
                    messagebox.showinfo("Éxito", "Cambios guardados correctamente en la base de datos.")
                    
                except ValueError as ve:
                    messagebox.showerror("Error de Validación", str(ve))
                    ventana.lift()
                    ventana.focus_force()
                    return
                except Exception as ex:
                    messagebox.showerror("Error", f"Error inesperado al guardar: {str(ex)}")
                    ventana.destroy()
                    return
    
                # Si éxito, cerrar ventana y refrescar
                ventana.destroy()
                self.refrescar_todo()
            
            def cancelar():
                ventana.destroy()
            
            # Botón Guardar cambios
            tk.Button(frame_botones, text="Guardar cambios", command=guardar_cambios,
                    bg="#4caf50", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)
            
            # Botón Cancelar
            tk.Button(frame_botones, text="Cancelar", command=cancelar,
                    bg="#f44336", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)
    def ventana_modificar_reserva(self):
        # Ventana para pedir ID
        ventana_id = tk.Toplevel(self.root)
        ventana_id.title("Modificar Reserva")
        ventana_id.geometry("300x150")
        ventana_id.configure(bg="#f0f4f8")
        ventana_id.resizable(False, False)
        ventana_id.transient(self.root)
        ventana_id.grab_set()  # Modal
        
        tk.Label(ventana_id, text="Ingrese el ID de la reserva a modificar:", font=("Helvetica", 12), bg="#f0f4f8").pack(pady=20)
        
        entry_id = tk.Entry(ventana_id, width=10, font=("Helvetica", 12))
        entry_id.pack(pady=10)
        
        def confirmar_id():
            id_str = entry_id.get().strip()
            if not id_str.isdigit():
                messagebox.showerror("Error", "El ID debe ser un número entero.")
                return
            id_res = int(id_str)
            ventana_id.destroy()
            self._abrir_ventana_edicion_reserva(id_res)
        
        tk.Button(ventana_id, text="Confirmar", command=confirmar_id, bg="#4caf50", fg="white", font=("Helvetica", 12, "bold")).pack(pady=10)
        
        # Bind Enter para confirmar
        entry_id.bind("<Return>", lambda e: confirmar_id())
        entry_id.focus()
    def ventana_modificar_reserva(self):
        # Ventana para pedir ID
        ventana_id = tk.Toplevel(self.root)
        ventana_id.title("Modificar Reserva")
        ventana_id.geometry("300x150")
        ventana_id.configure(bg="#f0f4f8")
        ventana_id.resizable(False, False)
        ventana_id.transient(self.root)
        ventana_id.grab_set()  # Modal
        
        tk.Label(ventana_id, text="Ingrese el ID de la reserva a modificar:", font=("Helvetica", 12), bg="#f0f4f8").pack(pady=20)
        
        entry_id = tk.Entry(ventana_id, width=10, font=("Helvetica", 12))
        entry_id.pack(pady=10)
        
        def confirmar_id():
            id_str = entry_id.get().strip()
            if not id_str.isdigit():
                messagebox.showerror("Error", "El ID debe ser un número entero.")
                return
            id_res = int(id_str)
            ventana_id.destroy()
            self._abrir_ventana_edicion_reserva(id_res)
        
        tk.Button(ventana_id, text="Confirmar", command=confirmar_id, bg="#4caf50", fg="white", font=("Helvetica", 12, "bold")).pack(pady=10)
        
        # Bind Enter para confirmar
        entry_id.bind("<Return>", lambda e: confirmar_id())
        entry_id.focus()
    
    def _abrir_ventana_edicion_reserva(self, id_reserva):
        # Verificar existencia
        reservas, errores = self.reserva_db.obtener_todos()
        if errores:
            messagebox.showerror("Error", "Errores en datos de reservas. No se puede modificar.")
            return
        reserva_orig = next((r for r in reservas if r.id_reserva == id_reserva), None)
        if not reserva_orig:
            messagebox.showerror("Error", f"No existe reserva con ID {id_reserva}.")
            return
        
        # Cargar listas para combos
        pasajeros, _ = self.pasajero_db.obtener_todos()
        vuelos, _ = self.vuelo_db.obtener_todos()
        
        # Crear ventana auxiliar
        ventana = tk.Toplevel(self.root)
        ventana.title("Modificar Reserva")
        ventana.geometry("500x500")
        ventana.configure(bg="#f0f4f8")
        ventana.resizable(False, False)
        
        # Frame principal para los campos
        frame_campos = tk.Frame(ventana, bg="#f0f4f8")
        frame_campos.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        
        # Diccionario para almacenar las entradas/combos y botones
        widgets = {}
        botones_editar = {}
        
        row = 0
        
        # Campo 1: ID Reserva
        tk.Label(frame_campos, text="ID Reserva:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_id_res = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_id_res.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_id_res.config(state="normal")
        entry_id_res.insert(0, str(reserva_orig.id_reserva))
        entry_id_res.config(state="disabled")
        widgets['id_reserva'] = entry_id_res
        
        def crear_habilitar_edicion_id_res(k='id_reserva', e=entry_id_res):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_id_res = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                      command=crear_habilitar_edicion_id_res())
        btn_editar_id_res.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['id_reserva'] = btn_editar_id_res
        row += 1
        
        # Campo 2: ID Pasajero (Entry con botón editar)
        tk.Label(frame_campos, text="ID Pasajero:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_id_pas = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_id_pas.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_id_pas.config(state="normal")
        entry_id_pas.insert(0, str(reserva_orig.id_pasajero))
        entry_id_pas.config(state="disabled")
        widgets['id_pasajero'] = entry_id_pas
        
        def crear_habilitar_edicion_id_pas(k='id_pasajero', e=entry_id_pas):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_id_pas = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                      command=crear_habilitar_edicion_id_pas())
        btn_editar_id_pas.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['id_pasajero'] = btn_editar_id_pas
        row += 1
        
        # Campo 3: ID Vuelo (Combobox)
        tk.Label(frame_campos, text="ID Vuelo:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        
        opciones_vuelos = [f"{v.id_vuelo}: {v.destino} - {v.fecha}" for v in vuelos]
        var_vuelo = tk.StringVar()
        combo_vuelo = ttk.Combobox(frame_campos, textvariable=var_vuelo, values=opciones_vuelos, state="readonly", width=35)
        combo_vuelo.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        
        # Seleccionar el actual
        opcion_actual_vue = next((opt for opt in opciones_vuelos if opt.startswith(f"{reserva_orig.id_vuelo}:")), None)
        if opcion_actual_vue:
            var_vuelo.set(opcion_actual_vue)
        else:
            var_vuelo.set("")
        
        # No botón editar para combo
        tk.Label(frame_campos, text="Seleccionar", font=("Helvetica", 9), bg="#f0f4f8", fg="gray").grid(row=row, column=2, padx=5, pady=5)
        row += 1
        
        # Campo 4: Fecha Reserva
        tk.Label(frame_campos, text="Fecha Reserva:", font=("Helvetica", 10), bg="#f0f4f8").grid(row=row, column=0, sticky="w", padx=5, pady=5)
        entry_fecha_res = tk.Entry(frame_campos, width=30, font=("Helvetica", 10), state="disabled")
        entry_fecha_res.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        entry_fecha_res.config(state="normal")
        entry_fecha_res.insert(0, reserva_orig.fecha_reserva)
        entry_fecha_res.config(state="disabled")
        widgets['fecha_reserva'] = entry_fecha_res
        
        def crear_habilitar_edicion_fecha(k='fecha_reserva', e=entry_fecha_res):
            def habilitar():
                e.config(state="normal")
                btn = botones_editar[k]
                def bloquear():
                    e.config(state="disabled")
                    btn.config(text="Editar", command=habilitar)
                btn.config(text="Bloquear", command=bloquear)
            return habilitar
        
        btn_editar_fecha = tk.Button(frame_campos, text="Editar", bg="#ff9800", fg="white", font=("Helvetica", 9, "bold"), width=8,
                                     command=crear_habilitar_edicion_fecha())
        btn_editar_fecha.grid(row=row, column=2, padx=5, pady=5)
        botones_editar['fecha_reserva'] = btn_editar_fecha
        row += 1
        
        # Configurar peso de columnas para que la entry se expanda
        frame_campos.columnconfigure(1, weight=1)
        
        # Frame para botones de acción
        frame_botones = tk.Frame(ventana, bg="#f0f4f8")
        frame_botones.pack(pady=20)
        
        def guardar_cambios():
            try:
                # Recolectar valores nuevos
                nuevo_id_reserva_str = widgets['id_reserva'].get().strip()
                if not nuevo_id_reserva_str.isdigit():
                    raise ValueError("ID de reserva debe ser un número entero.")
                nuevo_id_reserva = int(nuevo_id_reserva_str)
                old_id_reserva = id_reserva
                if nuevo_id_reserva != old_id_reserva:
                    if self.reserva_db.existe_id(nuevo_id_reserva):
                        raise ValueError(f"El ID de reserva {nuevo_id_reserva} ya existe en la base de datos.")
                
                # Parsear ID Pasajero del entry
                nuevo_id_pasajero_str = widgets['id_pasajero'].get().strip()
                if not nuevo_id_pasajero_str.isdigit():
                    raise ValueError("ID de pasajero debe ser un número entero.")
                nuevo_id_pasajero = int(nuevo_id_pasajero_str)
                old_id_pasajero = reserva_orig.id_pasajero
                if nuevo_id_pasajero != old_id_pasajero:
                    if self.pasajero_db.existe_id(nuevo_id_pasajero):
                        raise ValueError(f"El ID de pasajero {nuevo_id_pasajero} ya existe en la base de datos.")
                    # Si es nuevo ID, verificar que el viejo existe para copiar datos
                    if not self.pasajero_db.existe_id(old_id_pasajero):
                        raise ValueError(f"El ID de pasajero original {old_id_pasajero} no existe en la base de datos.")
                
                # Parsear ID Vuelo del combo
                seleccion_vuelo = var_vuelo.get().strip()
                if not seleccion_vuelo:
                    raise ValueError("Debe seleccionar un vuelo.")
                nuevo_id_vuelo = int(seleccion_vuelo.split(':')[0].strip())
                if not self.vuelo_db.existe_id(nuevo_id_vuelo):
                    raise ValueError(f"El ID de vuelo {nuevo_id_vuelo} no existe en la base de datos.")
                
                # Verificar que la combinación (nuevo_id_pasajero, nuevo_id_vuelo) no exista ya en otra reserva (siempre excluir la reserva original, ya que se removerá)
                reservas_temp, _ = self.reserva_db.obtener_todos()
                if any(r.id_pasajero == nuevo_id_pasajero and r.id_vuelo == nuevo_id_vuelo and r.id_reserva != old_id_reserva 
                       for r in reservas_temp):
                    raise ValueError(f"La combinación de pasajero ID {nuevo_id_pasajero} y vuelo ID {nuevo_id_vuelo} ya existe en otra reserva.")
                
                # Actualizar fecha_reserva a la fecha actual
                from datetime import datetime
                fecha_reserva_actual = datetime.now().strftime("%Y-%m-%d")
                
                # Recargar listas actualizadas para consistencia
                pasajeros, _ = self.pasajero_db.obtener_todos()
                reservas, _ = self.reserva_db.obtener_todos()
                
                # Si se cambia el ID de pasajero a uno nuevo, renombrar globalmente (copiar datos y actualizar todas las reservas)
                if nuevo_id_pasajero != old_id_pasajero:
                    # Encontrar y copiar datos del pasajero original
                    old_pasajero = next((p for p in pasajeros if p.id_pasajero == old_id_pasajero), None)
                    if old_pasajero:
                        # Remover el viejo pasajero
                        pasajeros = [p for p in pasajeros if p.id_pasajero != old_id_pasajero]
                        # Crear nuevo con datos copiados
                        nuevo_pasajero = Pasajero(nuevo_id_pasajero, old_pasajero.nombre, old_pasajero.pasaporte)
                        pasajeros.append(nuevo_pasajero)
                        self.pasajero_db.sobrescribir_todos(pasajeros)
                        # Actualizar TODAS las reservas que referencien el viejo ID al nuevo
                        for r in reservas:
                            if r.id_pasajero == old_id_pasajero:
                                r.id_pasajero = nuevo_id_pasajero
                
                # Actualizar reserva actual (migrar datos si ID cambia)
                if nuevo_id_reserva == old_id_reserva:
                    # Actualizar existente
                    updated = False
                    for r in reservas:
                        if r.id_reserva == old_id_reserva:
                            r.id_pasajero = nuevo_id_pasajero
                            r.id_vuelo = nuevo_id_vuelo
                            r.fecha_reserva = fecha_reserva_actual
                            updated = True
                            break
                    if not updated:
                        raise ValueError("No se encontró la reserva para actualizar.")
                else:
                    # Remover el registro original y crear uno nuevo con los datos migrados
                    reservas = [r for r in reservas if r.id_reserva != old_id_reserva]
                    nueva_reserva = Reserva(nuevo_id_reserva, nuevo_id_vuelo, nuevo_id_pasajero, fecha_reserva_actual)
                    reservas.append(nueva_reserva)
                self.reserva_db.sobrescribir_todos(reservas)
                
                messagebox.showinfo("Éxito", "Cambios guardados correctamente en la base de datos.")
                
            except ValueError as ve:
                messagebox.showerror("Error de Validación", str(ve))
                ventana.lift()
                ventana.focus_force()
                return
            except Exception as ex:
                messagebox.showerror("Error", f"Error inesperado al guardar: {str(ex)}")
                ventana.destroy()
                return
            
            # Si éxito, cerrar ventana y refrescar
            ventana.destroy()
            self.refrescar_todo()
            
        def cancelar():
            ventana.destroy()
        
        # Botón Guardar cambios
        tk.Button(frame_botones, text="Guardar cambios", command=guardar_cambios,
                  bg="#4caf50", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)
        
        # Botón Cancelar
        tk.Button(frame_botones, text="Cancelar", command=cancelar,
                  bg="#f44336", fg="white", font=("Helvetica", 12, "bold"), width=15).pack(side=tk.LEFT, padx=10)

# -------------------------
# EJECUCIÓN
# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
    
