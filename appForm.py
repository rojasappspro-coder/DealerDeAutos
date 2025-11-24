import tkinter as tk
from tkinter import ttk, messagebox
import os
from dotenv import load_dotenv
from supabase import create_client, Client

# ==========================================
# 1. GESTOR DE BASE DE DATOS
# ==========================================
class DatabaseManager:
    def __init__(self):
        load_dotenv()
        url: str = os.environ.get("SUPABASE_URL")
        key: str = os.environ.get("SUPABASE_KEY")
        
        if not url or not key:
            messagebox.showerror("Error Crítico", "No se encontraron las credenciales de Supabase en el archivo .env")
            raise ValueError("Credenciales faltantes")
            
        self.supabase: Client = create_client(url, key)

    def select(self, table, column="*", value=None):
        try:
            query = self.supabase.table(table).select("*")
            if column and value:
                query = query.eq(column, value)
            return query.execute()
        except Exception as e:
            messagebox.showerror("Error DB", f"Error al leer datos: {e}")
            return None

    def insert(self, table, data):
        try:
            self.supabase.table(table).insert(data).execute()
            return True
        except Exception as e:
            messagebox.showerror("Error DB", f"Error al insertar: {e}")
            return False

    def update(self, table, data, id_column, id_value):
        try:
            self.supabase.table(table).update(data).eq(id_column, id_value).execute()
            return True
        except Exception as e:
            messagebox.showerror("Error DB", f"Error al actualizar: {e}")
            return False

    def delete(self, table, id_column, id_value):
        try:
            self.supabase.table(table).delete().eq(id_column, id_value).execute()
            return True
        except Exception as e:
            messagebox.showerror("Error DB", f"Error al eliminar: {e}")
            return False

# ==========================================
# 2. MÓDULO DE CLIENTES
# ==========================================
class ClientesFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db = db_manager
        self.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Botones
        frame_controles = ttk.Frame(self)
        frame_controles.pack(fill="x", pady=5)
        ttk.Button(frame_controles, text="Refrescar", command=self.cargar_datos).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Nuevo Cliente", command=self.abrir_ventana_crear).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Editar", command=self.abrir_ventana_editar).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Eliminar", command=self.eliminar).pack(side="left", padx=5)

        # Tabla
        self.tree = ttk.Treeview(self, columns=("ID", "Nombre", "Apellido", "Teléfono", "Email"), show="headings")
        self.tree.heading("ID", text="ID"); self.tree.heading("Nombre", text="Nombre")
        self.tree.heading("Apellido", text="Apellido"); self.tree.heading("Teléfono", text="Teléfono")
        self.tree.heading("Email", text="Email")
        self.tree.pack(fill="both", expand=True)
        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        response = self.db.select("customers")
        if response and response.data:
            for d in response.data:
                self.tree.insert("", "end", values=(d.get("customer_id"), d.get("first_name"), d.get("last_name"), d.get("phone"), d.get("email")))

    def abrir_ventana_crear(self): FormularioCliente(self, self.db, "crear")
    
    def abrir_ventana_editar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un cliente")
        datos = self.tree.item(sel[0])['values']
        FormularioCliente(self, self.db, "editar", datos)

    def eliminar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un cliente")
        id_val = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar cliente?"):
            if self.db.delete("customers", "customer_id", id_val): self.cargar_datos()

class FormularioCliente(tk.Toplevel):
    def __init__(self, parent, db, modo="crear", datos=None):
        super().__init__(parent)
        self.db = db; self.parent = parent; self.modo = modo
        self.title(f"{modo.capitalize()} Cliente")
        self.geometry("400x350")
        
        self.vars = {"customer_id": tk.StringVar(), "first_name": tk.StringVar(), "last_name": tk.StringVar(), "phone": tk.StringVar(), "email": tk.StringVar()}
        labels = ["ID", "Nombre", "Apellido", "Teléfono", "Email"]
        keys = ["customer_id", "first_name", "last_name", "phone", "email"]

        for i, key in enumerate(keys):
            f = ttk.Frame(self); f.pack(fill="x", padx=20, pady=5)
            ttk.Label(f, text=labels[i], width=15).pack(side="left")
            e = ttk.Entry(f, textvariable=self.vars[key])
            e.pack(side="right", expand=True, fill="x")
            if key == "customer_id" and modo == "editar": e.config(state="readonly")

        if modo == "editar" and datos:
            for i, val in enumerate(datos): self.vars[keys[i]].set(val)

        ttk.Button(self, text="Guardar", command=self.guardar).pack(pady=20)

    def guardar(self):
        try:
            data = {k: v.get() for k, v in self.vars.items()}
            data["customer_id"] = int(data["customer_id"])
            if self.modo == "crear": ok = self.db.insert("customers", data)
            else: pk = data.pop("customer_id"); ok = self.db.update("customers", data, "customer_id", pk)
            if ok: self.parent.cargar_datos(); self.destroy()
        except ValueError: messagebox.showerror("Error", "ID debe ser numérico")

# ==========================================
# 3. MÓDULO DE VEHÍCULOS
# ==========================================
class VehiculosFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db = db_manager
        self.pack(fill="both", expand=True, padx=10, pady=10)
        
        frame_controles = ttk.Frame(self)
        frame_controles.pack(fill="x", pady=5)
        ttk.Button(frame_controles, text="Refrescar", command=self.cargar_datos).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Nuevo Auto", command=self.abrir_ventana_crear).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Editar", command=self.abrir_ventana_editar).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Eliminar", command=self.eliminar).pack(side="left", padx=5)

        cols = ("ID", "VIN", "Marca", "Modelo", "Año", "Color", "Precio", "Estado")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols: self.tree.heading(c, text=c); self.tree.column(c, width=80)
        self.tree.pack(fill="both", expand=True)
        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        response = self.db.select("vehicles")
        if response and response.data:
            for d in response.data:
                self.tree.insert("", "end", values=(d.get("vehicle_id"), d.get("vin"), d.get("make"), d.get("model"), d.get("year"), d.get("color"), d.get("sale_price"), d.get("status")))

    def abrir_ventana_crear(self): FormularioVehiculo(self, self.db, "crear")
    
    def abrir_ventana_editar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un vehículo")
        datos = self.tree.item(sel[0])['values']
        FormularioVehiculo(self, self.db, "editar", datos)

    def eliminar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un vehículo")
        id_val = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar vehículo?"):
            if self.db.delete("vehicles", "vehicle_id", id_val): self.cargar_datos()

class FormularioVehiculo(tk.Toplevel):
    def __init__(self, parent, db, modo="crear", datos=None):
        super().__init__(parent)
        self.db = db; self.parent = parent; self.modo = modo
        self.title(f"{modo.capitalize()} Vehículo")
        self.geometry("400x450")
        
        self.vars = {k: tk.StringVar() for k in ["vehicle_id", "vin", "make", "model", "year", "color", "sale_price", "status"]}
        keys = list(self.vars.keys())
        labels = ["ID", "VIN", "Marca", "Modelo", "Año", "Color", "Precio", "Estado"]

        for i, key in enumerate(keys):
            f = ttk.Frame(self); f.pack(fill="x", padx=20, pady=5)
            ttk.Label(f, text=labels[i], width=15).pack(side="left")
            e = ttk.Entry(f, textvariable=self.vars[key])
            e.pack(side="right", expand=True, fill="x")
            if key == "vehicle_id" and modo == "editar": e.config(state="readonly")

        if modo == "editar" and datos:
            for i, val in enumerate(datos): self.vars[keys[i]].set(val)

        ttk.Button(self, text="Guardar", command=self.guardar).pack(pady=15)

    def guardar(self):
        try:
            data = {k: v.get() for k, v in self.vars.items()}
            data["vehicle_id"] = int(data["vehicle_id"])
            data["year"] = int(data["year"])
            data["sale_price"] = float(data["sale_price"])
            
            if self.modo == "crear": ok = self.db.insert("vehicles", data)
            else: pk = data.pop("vehicle_id"); ok = self.db.update("vehicles", data, "vehicle_id", pk)
            if ok: self.parent.cargar_datos(); self.destroy()
        except ValueError: messagebox.showerror("Error", "Revise ID, Año y Precio (deben ser numéricos)")

# ==========================================
# 4. MÓDULO DE VENTAS
# ==========================================
class VentasFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db = db_manager
        self.pack(fill="both", expand=True, padx=10, pady=10)
        
        frame_controles = ttk.Frame(self)
        frame_controles.pack(fill="x", pady=5)
        ttk.Button(frame_controles, text="Refrescar", command=self.cargar_datos).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Nueva Venta", command=self.abrir_ventana_crear).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Editar", command=self.abrir_ventana_editar).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Eliminar", command=self.eliminar).pack(side="left", padx=5)

        cols = ("ID Venta", "ID Vehículo", "ID Cliente", "ID Empleado", "Fecha", "Precio Final")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols: self.tree.heading(c, text=c); self.tree.column(c, width=100)
        self.tree.pack(fill="both", expand=True)
        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        response = self.db.select("sales")
        if response and response.data:
            for d in response.data:
                self.tree.insert("", "end", values=(d.get("sale_id"), d.get("vehicle_id"), d.get("customer_id"), d.get("employee_id"), d.get("sale_date"), d.get("final_price")))

    def abrir_ventana_crear(self): FormularioVenta(self, self.db, "crear")
    
    def abrir_ventana_editar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione una venta")
        datos = self.tree.item(sel[0])['values']
        FormularioVenta(self, self.db, "editar", datos)

    def eliminar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione una venta")
        id_val = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar venta?"):
            if self.db.delete("sales", "sale_id", id_val): self.cargar_datos()

class FormularioVenta(tk.Toplevel):
    def __init__(self, parent, db, modo="crear", datos=None):
        super().__init__(parent)
        self.db = db; self.parent = parent; self.modo = modo
        self.title(f"{modo.capitalize()} Venta")
        self.geometry("400x400")
        
        self.vars = {k: tk.StringVar() for k in ["sale_id", "vehicle_id", "customer_id", "employee_id", "sale_date", "final_price"]}
        keys = list(self.vars.keys())
        labels = ["ID Venta", "ID Vehículo", "ID Cliente", "ID Empleado", "Fecha (YYYY-MM-DD)", "Precio Final"]

        for i, key in enumerate(keys):
            f = ttk.Frame(self); f.pack(fill="x", padx=20, pady=5)
            ttk.Label(f, text=labels[i], width=15).pack(side="left")
            e = ttk.Entry(f, textvariable=self.vars[key])
            e.pack(side="right", expand=True, fill="x")
            if key == "sale_id" and modo == "editar": e.config(state="readonly")

        if modo == "editar" and datos:
            for i, val in enumerate(datos): self.vars[keys[i]].set(val)

        ttk.Button(self, text="Guardar", command=self.guardar).pack(pady=15)

    def guardar(self):
        try:
            data = {k: v.get() for k, v in self.vars.items()}
            for f in ["sale_id", "vehicle_id", "customer_id", "employee_id"]: data[f] = int(data[f])
            data["final_price"] = float(data["final_price"])
            
            if self.modo == "crear": ok = self.db.insert("sales", data)
            else: pk = data.pop("sale_id"); ok = self.db.update("sales", data, "sale_id", pk)
            if ok: self.parent.cargar_datos(); self.destroy()
        except ValueError: messagebox.showerror("Error", "Revise que IDs y Precios sean numéricos")

# ==========================================
# 5. MÓDULO DE EMPLEADOS (CORREGIDO SEGÚN TU BD)
# ==========================================
class EmpleadosFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db = db_manager
        self.pack(fill="both", expand=True, padx=10, pady=10)
        
        frame_controles = ttk.Frame(self)
        frame_controles.pack(fill="x", pady=5)
        ttk.Button(frame_controles, text="Refrescar", command=self.cargar_datos).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Nuevo Empleado", command=self.abrir_ventana_crear).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Editar", command=self.abrir_ventana_editar).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Eliminar", command=self.eliminar).pack(side="left", padx=5)

        # COLUMNAS ACTUALIZADAS A TU BASE DE DATOS REAL
        cols = ("ID", "Nombre", "Apellido", "Puesto (Job Title)", "Fecha Contrato")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols: self.tree.heading(c, text=c)
        self.tree.pack(fill="both", expand=True)
        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        response = self.db.select("employees")
        if response and response.data:
            for d in response.data:
                # AQUÍ ESTABA EL ERROR: Usamos las claves exactas de tu foto
                self.tree.insert("", "end", values=(
                    d.get("employee_id"), 
                    d.get("first_name"), 
                    d.get("last_name"), 
                    d.get("job_title"),  # Antes era 'position'
                    d.get("hire_date")   # Antes era 'phone/email'
                ))

    def abrir_ventana_crear(self): FormularioEmpleado(self, self.db, "crear")
    
    def abrir_ventana_editar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un empleado")
        datos = self.tree.item(sel[0])['values']
        FormularioEmpleado(self, self.db, "editar", datos)

    def eliminar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un empleado")
        id_val = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar empleado?"):
            if self.db.delete("employees", "employee_id", id_val): self.cargar_datos()

class FormularioEmpleado(tk.Toplevel):
    def __init__(self, parent, db, modo="crear", datos=None):
        super().__init__(parent)
        self.db = db; self.parent = parent; self.modo = modo
        self.title(f"{modo.capitalize()} Empleado")
        self.geometry("400x300")
        
        # VARIABLES ACTUALIZADAS
        self.vars = {
            "employee_id": tk.StringVar(), 
            "first_name": tk.StringVar(), 
            "last_name": tk.StringVar(), 
            "job_title": tk.StringVar(), 
            "hire_date": tk.StringVar()
        }
        keys = list(self.vars.keys())
        labels = ["ID", "Nombre", "Apellido", "Puesto (Job Title)", "Fecha (YYYY-MM-DD)"]

        for i, key in enumerate(keys):
            f = ttk.Frame(self); f.pack(fill="x", padx=20, pady=5)
            ttk.Label(f, text=labels[i], width=15).pack(side="left")
            e = ttk.Entry(f, textvariable=self.vars[key])
            e.pack(side="right", expand=True, fill="x")
            if key == "employee_id" and modo == "editar": e.config(state="readonly")

        if modo == "editar" and datos:
            for i, val in enumerate(datos): self.vars[keys[i]].set(val)

        ttk.Button(self, text="Guardar", command=self.guardar).pack(pady=15)

    def guardar(self):
        try:
            data = {k: v.get() for k, v in self.vars.items()}
            data["employee_id"] = int(data["employee_id"])
            if self.modo == "crear": ok = self.db.insert("employees", data)
            else: pk = data.pop("employee_id"); ok = self.db.update("employees", data, "employee_id", pk)
            if ok: self.parent.cargar_datos(); self.destroy()
        except ValueError: messagebox.showerror("Error", "ID debe ser numérico")


# ==========================================
# 6. MÓDULO DE SERVICIOS (CORREGIDO SEGÚN TU BD)
# ==========================================
class ServiciosFrame(ttk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db = db_manager
        self.pack(fill="both", expand=True, padx=10, pady=10)
        
        frame_controles = ttk.Frame(self)
        frame_controles.pack(fill="x", pady=5)
        ttk.Button(frame_controles, text="Refrescar", command=self.cargar_datos).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Nuevo Servicio", command=self.abrir_ventana_crear).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Editar", command=self.abrir_ventana_editar).pack(side="left", padx=5)
        ttk.Button(frame_controles, text="Eliminar", command=self.eliminar).pack(side="left", padx=5)

        # COLUMNAS ACTUALIZADAS: Costo en vez de Precio, Fecha y ID Vehiculo
        cols = ("ID Servicio", "ID Vehículo", "Fecha", "Descripción", "Costo")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols: self.tree.heading(c, text=c)
        self.tree.pack(fill="both", expand=True)
        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        response = self.db.select("services")
        if response and response.data:
            for d in response.data:
                # AQUÍ ESTABA EL ERROR: Usamos 'cost', 'vehicle_id', 'service_date'
                self.tree.insert("", "end", values=(
                    d.get("service_id"), 
                    d.get("vehicle_id"),
                    d.get("service_date"),
                    d.get("description"), 
                    d.get("cost") # Antes era 'price'
                ))

    def abrir_ventana_crear(self): FormularioServicio(self, self.db, "crear")
    
    def abrir_ventana_editar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un servicio")
        datos = self.tree.item(sel[0])['values']
        FormularioServicio(self, self.db, "editar", datos)

    def eliminar(self):
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Atención", "Seleccione un servicio")
        id_val = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar servicio?"):
            if self.db.delete("services", "service_id", id_val): self.cargar_datos()

class FormularioServicio(tk.Toplevel):
    def __init__(self, parent, db, modo="crear", datos=None):
        super().__init__(parent)
        self.db = db; self.parent = parent; self.modo = modo
        self.title(f"{modo.capitalize()} Servicio")
        self.geometry("400x350")
        
        # VARIABLES ACTUALIZADAS
        self.vars = {
            "service_id": tk.StringVar(), 
            "vehicle_id": tk.StringVar(), 
            "service_date": tk.StringVar(), 
            "description": tk.StringVar(), 
            "cost": tk.StringVar()
        }
        keys = list(self.vars.keys())
        labels = ["ID Servicio", "ID Vehículo", "Fecha (YYYY-MM-DD)", "Descripción", "Costo"]

        for i, key in enumerate(keys):
            f = ttk.Frame(self); f.pack(fill="x", padx=20, pady=5)
            ttk.Label(f, text=labels[i], width=15).pack(side="left")
            e = ttk.Entry(f, textvariable=self.vars[key])
            e.pack(side="right", expand=True, fill="x")
            if key == "service_id" and modo == "editar": e.config(state="readonly")

        if modo == "editar" and datos:
            for i, val in enumerate(datos): self.vars[keys[i]].set(val)

        ttk.Button(self, text="Guardar", command=self.guardar).pack(pady=15)

    def guardar(self):
        try:
            data = {k: v.get() for k, v in self.vars.items()}
            data["service_id"] = int(data["service_id"])
            data["vehicle_id"] = int(data["vehicle_id"])
            data["cost"] = float(data["cost"])
            # service_date se queda como string
            
            if self.modo == "crear": ok = self.db.insert("services", data)
            else: pk = data.pop("service_id"); ok = self.db.update("services", data, "service_id", pk)
            if ok: self.parent.cargar_datos(); self.destroy()
        except ValueError: messagebox.showerror("Error", "Revise los campos numéricos (IDs y Costo)")

# ==========================================
# 7. APLICACIÓN PRINCIPAL (MAIN)
# ==========================================
class DealerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Gestión del Dealer de Autos")
        self.geometry("1100x700")

        # Intentar conectar
        try:
            self.db_manager = DatabaseManager()
        except Exception:
            self.destroy()
            return

        # Notebook (Pestañas)
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        # Agregar todas las pestañas
        notebook.add(ClientesFrame(notebook, self.db_manager), text="Clientes")
        notebook.add(VehiculosFrame(notebook, self.db_manager), text="Vehículos")
        notebook.add(VentasFrame(notebook, self.db_manager), text="Ventas")
        notebook.add(EmpleadosFrame(notebook, self.db_manager), text="Empleados")
        notebook.add(ServiciosFrame(notebook, self.db_manager), text="Servicios")

if __name__ == "__main__":
    app = DealerApp()
    app.mainloop()