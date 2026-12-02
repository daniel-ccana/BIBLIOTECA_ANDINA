import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta
from modelos import Libro, Lector, Estudiante, Docente, Prestamo


class BibliotecaGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sistema de Gestión de Préstamos Bibliotecarios - Biblioteca Andina")
        self.root.geometry("880x600")
        self.root.resizable(False, False)

        self.lectores: list[Lector] = [
            Estudiante("E001", "Ana Pérez"),
            Estudiante("E002", "Carlos Mendoza"),
            Docente("D001", "Mg. Rildo Tapia"),
            Docente("D002", "Dra. Elena Quispe"),
        ]

        self.catalogo: list[Libro] = [
            Libro("978-0132350884", "Clean Code", "Robert C. Martin", 3),
            Libro("978-0307474728", "Cien años de soledad", "Gabriel García Márquez", 3),
            Libro("978-0201633610", "Design Patterns", "Erich Gamma et al.", 2),
            Libro("978-1492056355", "Fluent Python", "Luciano Ramalho", 2),
            Libro("978-8497592208", "El Aleph", "Jorge Luis Borges", 1),
            Libro("978-0134494166", "Clean Architecture", "Robert C. Martin", 0),
        ]

        self.historial_prestamos: list[Prestamo] = []
        self.contador_prestamos: int = 1
        self.prestamo_actual: Prestamo | None = None

        self._construir_interfaz()
        self._inicializar_ficha_prestamo()
        self._actualizar_combo_libros()

    def _construir_interfaz(self) -> None:
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- ZONA 1: DATOS DEL PRÉSTAMO ---
        lf_datos = ttk.LabelFrame(main_frame, text="1. DATOS DEL PRÉSTAMO", padding=10)
        lf_datos.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(lf_datos, text="Lector:").pack(side=tk.LEFT, padx=(0, 5))
        self.combo_lector = ttk.Combobox(lf_datos, state="readonly", width=35)
        self.combo_lector["values"] = [
            f"{l.tipo_perfil} - {l.nombre}" for l in self.lectores
        ]
        self.combo_lector.current(0)
        self.combo_lector.pack(side=tk.LEFT, padx=(0, 20))
        self.combo_lector.bind("<<ComboboxSelected>>", self._on_cambiar_lector)

        self.lbl_info_lector = ttk.Label(
            lf_datos, text="Límite: 2 libros | Plazo: 7 días", font=("Segoe UI", 9, "bold")
        )
        self.lbl_info_lector.pack(side=tk.LEFT)

        # --- ZONA 2: SELECCIÓN DE LIBROS ---
        lf_seleccion = ttk.LabelFrame(main_frame, text="2. SELECCIÓN DE LIBROS", padding=10)
        lf_seleccion.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(lf_seleccion, text="Libro Disponible:").pack(side=tk.LEFT, padx=(0, 5))
        self.combo_libros = ttk.Combobox(lf_seleccion, state="readonly", width=55)
        self.combo_libros.pack(side=tk.LEFT, padx=(0, 10))

        btn_agregar = ttk.Button(
            lf_seleccion, text="+ Agregar", command=self._on_agregar_libro
        )
        btn_agregar.pack(side=tk.LEFT)

        # --- ZONA 3: EJEMPLARES EN LA FICHA ACTUAL ---
        lf_ficha = ttk.LabelFrame(
            main_frame, text="3. EJEMPLARES EN LA FICHA ACTUAL (Composición)", padding=10
        )
        lf_ficha.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        cols_ficha = ("isbn", "titulo", "autor", "limite")
        self.tree_ficha = ttk.Treeview(
            lf_ficha, columns=cols_ficha, show="headings", height=4
        )
        self.tree_ficha.heading("isbn", text="ISBN")
        self.tree_ficha.heading("titulo", text="Título del Libro")
        self.tree_ficha.heading("autor", text="Autor")
        self.tree_ficha.heading("limite", text="F. Límite")

        self.tree_ficha.column("isbn", width=140, anchor=tk.CENTER)
        self.tree_ficha.column("titulo", width=310)
        self.tree_ficha.column("autor", width=230)
        self.tree_ficha.column("limite", width=120, anchor=tk.CENTER)
        self.tree_ficha.pack(fill=tk.X, pady=(0, 8))

        frame_botones_ficha = ttk.Frame(lf_ficha)
        frame_botones_ficha.pack(fill=tk.X)

        btn_quitar = ttk.Button(
            frame_botones_ficha,
            text="Quitar Libro Seleccionado",
            command=self._on_quitar_libro,
        )
        btn_quitar.pack(side=tk.LEFT)

        btn_confirmar = ttk.Button(
            frame_botones_ficha,
            text="Confirmar Préstamo",
            command=self._on_confirmar_prestamo,
        )
        btn_confirmar.pack(side=tk.RIGHT)

        # --- ZONA 4: HISTORIAL DE PRÉSTAMOS ACTIVOS ---
        lf_historial = ttk.LabelFrame(
            main_frame,
            text="4. HISTORIAL DE PRÉSTAMOS ACTIVOS (Control de Devoluciones)",
            padding=10,
        )
        lf_historial.pack(fill=tk.BOTH, expand=True)

        cols_hist = ("id", "lector", "cantidad", "inicio", "estado")
        self.tree_historial = ttk.Treeview(
            lf_historial, columns=cols_hist, show="headings", height=5
        )
        self.tree_historial.heading("id", text="ID")
        self.tree_historial.heading("lector", text="Lector")
        self.tree_historial.heading("cantidad", text="Cant. Libros")
        self.tree_historial.heading("inicio", text="F. Inicio")
        self.tree_historial.heading("estado", text="Estado")

        self.tree_historial.column("id", width=80, anchor=tk.CENTER)
        self.tree_historial.column("lector", width=300)
        self.tree_historial.column("cantidad", width=120, anchor=tk.CENTER)
        self.tree_historial.column("inicio", width=150, anchor=tk.CENTER)
        self.tree_historial.column("estado", width=150, anchor=tk.CENTER)
        self.tree_historial.pack(fill=tk.X, pady=(0, 8))

        frame_devolucion = ttk.Frame(lf_historial)
        frame_devolucion.pack(fill=tk.X)

        ttk.Label(frame_devolucion, text="Días de retraso simulados:").pack(
            side=tk.LEFT, padx=(0, 5)
        )
        self.spin_retraso = ttk.Spinbox(frame_devolucion, from_=0, to=60, width=6)
        self.spin_retraso.set(0)
        self.spin_retraso.pack(side=tk.LEFT, padx=(0, 15))

        btn_devolver = ttk.Button(
            frame_devolucion,
            text="Registrar Devolución y Calcular Mora",
            command=self._on_registrar_devolucion,
        )
        btn_devolver.pack(side=tk.LEFT)

    def _inicializar_ficha_prestamo(self) -> None:
        idx = self.combo_lector.current()
        lector = self.lectores[idx]
        self.lbl_info_lector.config(
            text=f"Límite: {lector.limite_libros()} libros | Plazo: {lector.dias_plazo()} días"
        )
        self.prestamo_actual = Prestamo(self.contador_prestamos, lector, date.today())
        self._refrescar_tabla_ficha()

    def _actualizar_combo_libros(self) -> None:
        indice_actual = self.combo_libros.current()
        self.combo_libros["values"] = [
            f"{b.isbn} - {b.titulo} (Disp: {b.disponibles})" for b in self.catalogo
        ]
        if indice_actual >= 0:
            self.combo_libros.current(indice_actual)
        elif self.catalogo:
            self.combo_libros.current(0)

    def _refrescar_tabla_ficha(self) -> None:
        for item in self.tree_ficha.get_children():
            self.tree_ficha.delete(item)

        if self.prestamo_actual:
            for det in self.prestamo_actual.detalles:
                self.tree_ficha.insert(
                    "",
                    tk.END,
                    values=(
                        det.libro.isbn,
                        det.libro.titulo,
                        det.libro.autor,
                        det.fecha_devolucion_estimada.strftime("%d/%m/%Y"),
                    ),
                )

    def _refrescar_tabla_historial(self) -> None:
        for item in self.tree_historial.get_children():
            self.tree_historial.delete(item)

        for p in self.historial_prestamos:
            etiqueta_perfil = "Est." if isinstance(p.lector, Estudiante) else "Doc."
            self.tree_historial.insert(
                "",
                tk.END,
                iid=str(p.id_prestamo),
                values=(
                    f"{p.id_prestamo:03d}",
                    f"{p.lector.nombre} ({etiqueta_perfil})",
                    len(p.detalles),
                    p.fecha_inicio.strftime("%d/%m/%Y"),
                    p.estado,
                ),
            )

    def _on_cambiar_lector(self, _event=None) -> None:
        self._inicializar_ficha_prestamo()

    def _on_agregar_libro(self) -> None:
        try:
            idx = self.combo_libros.current()
            if idx < 0:
                raise ValueError("Seleccione un libro del catálogo.")
            libro = self.catalogo[idx]
            if self.prestamo_actual:
                self.prestamo_actual.agregar_libro(libro)
                self._refrescar_tabla_ficha()
        except ValueError as e:
            messagebox.showwarning("Validación de Préstamo", str(e))

    def _on_quitar_libro(self) -> None:
        seleccion = self.tree_ficha.selection()
        if not seleccion:
            messagebox.showinfo("Atención", "Seleccione un libro de la ficha actual para quitarlo.")
            return

        try:
            valores = self.tree_ficha.item(seleccion[0], "values")
            isbn = str(valores[0])
            if self.prestamo_actual:
                self.prestamo_actual.quitar_libro(isbn)
                self._refrescar_tabla_ficha()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _on_confirmar_prestamo(self) -> None:
        try:
            if not self.prestamo_actual:
                return
            self.prestamo_actual.confirmar_prestamo()
            self.historial_prestamos.append(self.prestamo_actual)
            self.contador_prestamos += 1

            self._actualizar_combo_libros()
            self._refrescar_tabla_historial()
            self._inicializar_ficha_prestamo()
            messagebox.showinfo("Éxito", "Préstamo registrado y stock actualizado correctamente.")
        except ValueError as e:
            messagebox.showwarning("No se pudo confirmar", str(e))

    def _on_registrar_devolucion(self) -> None:
        seleccion = self.tree_historial.selection()
        if not seleccion:
            messagebox.showinfo("Atención", "Seleccione un préstamo de la tabla inferior.")
            return

        try:
            dias_retraso = int(self.spin_retraso.get())
            if dias_retraso < 0:
                raise ValueError("Los días de retraso no pueden ser negativos.")

            id_buscado = int(seleccion[0])
            prestamo = next(
                (p for p in self.historial_prestamos if p.id_prestamo == id_buscado), None
            )
            if not prestamo:
                return

            fecha_limite = prestamo.detalles[0].fecha_devolucion_estimada
            fecha_real = fecha_limite + timedelta(days=dias_retraso)

            mora = prestamo.procesar_devolucion(fecha_real)
            self._actualizar_combo_libros()
            self._refrescar_tabla_historial()

            messagebox.showinfo(
                "Devolución Registrada",
                f"Préstamo {prestamo.id_prestamo:03d} devuelto con éxito.\n"
                f"Días de retraso: {dias_retraso}\n"
                f"Mora calculada: S/ {mora:.2f}",
            )
        except ValueError as e:
            messagebox.showwarning("Error en Devolución", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = BibliotecaGUI(root)
    root.mainloop()
