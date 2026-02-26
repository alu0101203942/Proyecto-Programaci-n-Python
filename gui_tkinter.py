import tkinter as tk
from tkinter import ttk, messagebox

from gestor.almacenamiento import cargar_datos, guardar_datos
from gestor.motor import validar_fecha, crear_gasto, actualizar_gasto


class GestorGastosApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestor de Gastos (Tkinter)")
        self.geometry("950x560")

        # Cargamos estructura completa, pero usaremos solo "gastos"
        self.datos = cargar_datos()
        self.gastos = self.datos["gastos"]

        self._crear_ui()
        self._refrescar_tabla()

    # ---------- UI ----------
    def _crear_ui(self):
        # Formulario
        form = ttk.LabelFrame(self, text="Añadir gasto")
        form.pack(fill="x", padx=10, pady=10)

        self.var_cantidad = tk.StringVar()
        self.var_categoria = tk.StringVar()
        self.var_descripcion = tk.StringVar()
        self.var_fecha = tk.StringVar()

        ttk.Label(form, text="Cantidad (€):").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(form, textvariable=self.var_cantidad, width=15).grid(row=0, column=1, padx=6, pady=6)

        ttk.Label(form, text="Categoría:").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(form, textvariable=self.var_categoria, width=20).grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(form, text="Descripción:").grid(row=0, column=4, padx=6, pady=6, sticky="w")
        ttk.Entry(form, textvariable=self.var_descripcion, width=35).grid(row=0, column=5, padx=6, pady=6)

        ttk.Label(form, text="Fecha (YYYY-MM-DD):").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(form, textvariable=self.var_fecha, width=15).grid(row=1, column=1, padx=6, pady=6)

        ttk.Button(form, text="Añadir", command=self._anadir).grid(row=1, column=3, padx=6, pady=6, sticky="w")
        ttk.Button(form, text="Guardar", command=self._guardar).grid(row=1, column=5, padx=6, pady=6, sticky="e")

        # Tabla
        tabla = ttk.LabelFrame(self, text="Gastos")
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("fecha", "categoria", "descripcion", "cantidad")
        self.tree = ttk.Treeview(tabla, columns=cols, show="headings", height=14)

        self.tree.heading("fecha", text="Fecha")
        self.tree.heading("categoria", text="Categoría")
        self.tree.heading("descripcion", text="Descripción")
        self.tree.heading("cantidad", text="Cantidad (€)")

        self.tree.column("fecha", width=120, anchor="w")
        self.tree.column("categoria", width=160, anchor="w")
        self.tree.column("descripcion", width=520, anchor="w")
        self.tree.column("cantidad", width=120, anchor="e")

        self.tree.pack(side="left", fill="both", expand=True)

        scroll = ttk.Scrollbar(tabla, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")

        # Botones inferiores
        bottom = ttk.Frame(self)
        bottom.pack(fill="x", padx=10, pady=(0, 10))

        ttk.Button(bottom, text="Eliminar seleccionado", command=self._eliminar).pack(side="left")
        ttk.Button(bottom, text="Editar seleccionado", command=self._editar).pack(side="left", padx=8)

    # ---------- Datos <-> Tabla ----------
    def _refrescar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for idx, g in enumerate(self.gastos):
            fecha = g.get("fecha", "Sin Fecha")
            categoria = g.get("categoria", "")
            descripcion = g.get("descripcion", "")
            cantidad = float(g.get("cantidad", 0.0))
            # iid = idx para poder localizarlo fácil
            self.tree.insert("", "end", iid=str(idx), values=(fecha, categoria, descripcion, f"{cantidad:.2f}"))

    def _guardar(self, silencioso=False):
        self.datos["gastos"] = self.gastos
        guardar_datos(self.datos)
        if not silencioso:
            messagebox.showinfo("Guardado", "Datos guardados correctamente.")

    # ---------- Acciones ----------
    def _anadir(self):
        # Cantidad
        txt = self.var_cantidad.get().strip().replace(",", ".")
        try:
            cantidad = float(txt)
        except ValueError:
            messagebox.showerror("Error", "Cantidad inválida. Ej: 12.50")
            return

        categoria = self.var_categoria.get().strip() or "sin categoría"
        descripcion = self.var_descripcion.get().strip() or "sin descripción"

        fecha_input = self.var_fecha.get().strip()
        fecha = validar_fecha(fecha_input)  # si está vacío, devuelve hoy
        if fecha is None:
            messagebox.showerror("Error", "Fecha inválida. Usa YYYY-MM-DD o déjala vacía.")
            return

        gasto = crear_gasto(cantidad, categoria, descripcion, fecha)
        self.gastos.append(gasto)

        # Limpiar formulario
        self.var_cantidad.set("")
        self.var_categoria.set("")
        self.var_descripcion.set("")
        self.var_fecha.set("")

        self._guardar(silencioso=True)
        self._refrescar_tabla()

    def _eliminar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecciona un gasto.")
            return

        idx = int(sel[0])
        g = self.gastos[idx]

        ok = messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar?\n\n{g.get('fecha','')} | {g.get('categoria','')} | {g.get('descripcion','')} | {g.get('cantidad',0)} €"
        )
        if not ok:
            return

        self.gastos.pop(idx)
        self._guardar(silencioso=True)
        self._refrescar_tabla()

    def _editar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecciona un gasto para editar.")
            return

        idx = int(sel[0])
        g = self.gastos[idx]

        # Ventana modal simple
        win = tk.Toplevel(self)
        win.title("Editar gasto")
        win.geometry("520x220")
        win.transient(self)
        win.grab_set()

        var_cant = tk.StringVar(value=str(g.get("cantidad", "")))
        var_cat = tk.StringVar(value=g.get("categoria", ""))
        var_desc = tk.StringVar(value=g.get("descripcion", ""))
        var_fecha = tk.StringVar(value=g.get("fecha", ""))

        ttk.Label(win, text="Cantidad (€):").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        ttk.Entry(win, textvariable=var_cant, width=20).grid(row=0, column=1, padx=8, pady=8)

        ttk.Label(win, text="Categoría:").grid(row=1, column=0, padx=8, pady=8, sticky="w")
        ttk.Entry(win, textvariable=var_cat, width=30).grid(row=1, column=1, padx=8, pady=8)

        ttk.Label(win, text="Descripción:").grid(row=2, column=0, padx=8, pady=8, sticky="w")
        ttk.Entry(win, textvariable=var_desc, width=45).grid(row=2, column=1, padx=8, pady=8)

        ttk.Label(win, text="Fecha (YYYY-MM-DD):").grid(row=3, column=0, padx=8, pady=8, sticky="w")
        ttk.Entry(win, textvariable=var_fecha, width=20).grid(row=3, column=1, padx=8, pady=8)

        def guardar_edicion():
            # Cantidad
            txt2 = var_cant.get().strip().replace(",", ".")
            try:
                nueva_cantidad = float(txt2)
            except ValueError:
                messagebox.showerror("Error", "Cantidad inválida.")
                return

            nueva_cat = var_cat.get().strip() or "sin categoría"
            nueva_desc = var_desc.get().strip() or "sin descripción"

            fecha_txt = var_fecha.get().strip()
            nueva_fecha = validar_fecha(fecha_txt)
            if nueva_fecha is None:
                messagebox.showerror("Error", "Fecha inválida. Usa YYYY-MM-DD o déjala vacía.")
                return

            actualizar_gasto(g, nueva_cantidad, nueva_cat, nueva_desc, nueva_fecha)
            self._guardar(silencioso=True)
            self._refrescar_tabla()
            win.destroy()

        ttk.Button(win, text="Guardar cambios", command=guardar_edicion).grid(row=4, column=1, padx=8, pady=12, sticky="e")
        ttk.Button(win, text="Cancelar", command=win.destroy).grid(row=4, column=0, padx=8, pady=12, sticky="w")


if __name__ == "__main__":
    app = GestorGastosApp()
    app.mainloop()
