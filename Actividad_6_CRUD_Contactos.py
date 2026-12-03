import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

ARCHIVO = Path(__file__).with_name("contactos.txt")

class Contacto:
    def __init__(self, identificacion, nombre, telefono):
        self.identificacion = identificacion
        self.nombre = nombre
        self.telefono = telefono

class GestorContactos:
    def __init__(self, ruta_archivo):
        self.ruta_archivo = Path(ruta_archivo)
        self.contactos = []
        self.cargarContactos()

    def cargarContactos(self):
        self.contactos = []
        if not self.ruta_archivo.exists():
            self.ruta_archivo.touch()
            return
        with self.ruta_archivo.open("r", encoding="utf-8") as archivo:
            for linea in archivo:
                partes = linea.rstrip("\n").split("|")
                if len(partes) == 3:
                    self.contactos.append(Contacto(*partes))

    def guardarContactos(self):
        with self.ruta_archivo.open("w", encoding="utf-8") as archivo:
            for c in self.contactos:
                archivo.write(f"{c.identificacion}|{c.nombre}|{c.telefono}\n")

    def buscarContacto(self, identificacion):
        for c in self.contactos:
            if c.identificacion == identificacion:
                return c
        return None

    def crearContacto(self, identificacion, nombre, telefono):
        if not all((identificacion, nombre, telefono)):
            raise ValueError("Todos los campos son obligatorios.")
        if self.buscarContacto(identificacion):
            raise ValueError("Ya existe un contacto con esa identificación.")
        self.contactos.append(Contacto(identificacion, nombre, telefono))
        self.guardarContactos()

    def leerContactos(self):
        self.cargarContactos()
        return self.contactos

    def actualizarContacto(self, identificacion, nombre, telefono):
        c = self.buscarContacto(identificacion)
        if c is None:
            raise ValueError("No se encontró el contacto.")
        if not nombre or not telefono:
            raise ValueError("Nombre y teléfono son obligatorios.")
        c.nombre, c.telefono = nombre, telefono
        self.guardarContactos()

    def eliminarContacto(self, identificacion):
        c = self.buscarContacto(identificacion)
        if c is None:
            raise ValueError("No se encontró el contacto.")
        self.contactos.remove(c)
        self.guardarContactos()

class VentanaPrincipal:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Gestión de contactos - CRUD")
        self.ventana.geometry("760x540")
        self.ventana.resizable(False, False)
        self.gestor = GestorContactos(ARCHIVO)
        self.crearInterfaz()
        self.mostrarContactos()

    def crearInterfaz(self):
        marco = ttk.Frame(self.ventana, padding=15)
        marco.pack(fill="both", expand=True)
        ttk.Label(marco, text="GESTIÓN DE CONTACTOS",
                  font=("Arial", 17, "bold")).pack(pady=(0, 12))
        formulario = ttk.LabelFrame(marco, text="Datos del contacto", padding=10)
        formulario.pack(fill="x", pady=5)
        self.entradas = {}
        for fila, (texto, clave) in enumerate([
            ("Identificación:", "identificacion"),
            ("Nombre completo:", "nombre"),
            ("Teléfono:", "telefono")
        ]):
            ttk.Label(formulario, text=texto).grid(row=fila, column=0, sticky="w", padx=5, pady=5)
            entrada = ttk.Entry(formulario, width=42)
            entrada.grid(row=fila, column=1, sticky="w", padx=5, pady=5)
            self.entradas[clave] = entrada

        botones = ttk.Frame(marco)
        botones.pack(pady=10)
        for columna, (texto, accion) in enumerate([
            ("CREATE", self.crear), ("READ", self.mostrarContactos),
            ("UPDATE", self.actualizar), ("DELETE", self.eliminar),
            ("LIMPIAR", self.limpiar)
        ]):
            ttk.Button(botones, text=texto, command=accion).grid(row=0, column=columna, padx=5)

        ttk.Label(marco, text="Contactos registrados:",
                  font=("Arial", 11, "bold")).pack(anchor="w", pady=(8, 4))
        self.tabla = ttk.Treeview(
            marco, columns=("identificacion", "nombre", "telefono"),
            show="headings", height=12
        )
        for col, titulo, ancho in [
            ("identificacion", "Identificación", 150),
            ("nombre", "Nombre", 280), ("telefono", "Teléfono", 180)
        ]:
            self.tabla.heading(col, text=titulo)
            self.tabla.column(col, width=ancho, anchor="center" if col != "nombre" else "w")
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionarContacto)
        ttk.Label(marco, text=f"Archivo: {ARCHIVO.name}",
                  foreground="gray").pack(anchor="w", pady=(7, 0))

    def obtenerDatos(self):
        return tuple(self.entradas[k].get().strip()
                     for k in ("identificacion", "nombre", "telefono"))

    def crear(self):
        try:
            self.gestor.crearContacto(*self.obtenerDatos())
            self.mostrarContactos()
            self.limpiar()
            messagebox.showinfo("CREATE", "Contacto creado correctamente.")
        except (ValueError, OSError) as error:
            messagebox.showerror("No se pudo crear", str(error))

    def mostrarContactos(self):
        try:
            contactos = self.gestor.leerContactos()
            for item in self.tabla.get_children():
                self.tabla.delete(item)
            for c in contactos:
                self.tabla.insert("", "end", values=(c.identificacion, c.nombre, c.telefono))
        except OSError as error:
            messagebox.showerror("Error de lectura", str(error))

    def actualizar(self):
        try:
            self.gestor.actualizarContacto(*self.obtenerDatos())
            self.mostrarContactos()
            self.limpiar()
            messagebox.showinfo("UPDATE", "Contacto actualizado correctamente.")
        except (ValueError, OSError) as error:
            messagebox.showerror("No se pudo actualizar", str(error))

    def eliminar(self):
        identificacion = self.entradas["identificacion"].get().strip()
        if not identificacion:
            messagebox.showwarning("Dato requerido", "Ingrese o seleccione la identificación.")
            return
        if not messagebox.askyesno("Confirmar", "¿Desea eliminar este contacto?"):
            return
        try:
            self.gestor.eliminarContacto(identificacion)
            self.mostrarContactos()
            self.limpiar()
            messagebox.showinfo("DELETE", "Contacto eliminado correctamente.")
        except (ValueError, OSError) as error:
            messagebox.showerror("No se pudo eliminar", str(error))

    def seleccionarContacto(self, evento=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        for clave, valor in zip(("identificacion", "nombre", "telefono"), valores):
            self.entradas[clave].delete(0, tk.END)
            self.entradas[clave].insert(0, valor)

    def limpiar(self):
        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)

class Principal:
    @staticmethod
    def main():
        ventana = tk.Tk()
        VentanaPrincipal(ventana)
        ventana.mainloop()

if __name__ == "__main__":
    Principal.main()
