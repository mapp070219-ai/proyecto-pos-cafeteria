import os
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="POS Cafetería API")

def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "cafeteria_db"),
        user=os.getenv("DB_USER", "admin"),
        password=os.getenv("DB_PASS", "password123"),
        cursor_factory=RealDictCursor
    )

class ProductoIn(BaseModel):
    nombre: str
    precio: float
    stock: int
    id_categoria: int

# ==========================================
# CRUD DE PRODUCTOS
# ==========================================

@app.get("/productos", tags=["CRUD Productos"])
def listar_productos():
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM productos ORDER BY id_producto;")
        return cur.fetchall()

@app.post("/productos", tags=["CRUD Productos"])
def crear_producto(prod: ProductoIn):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """INSERT INTO productos (nombre, precio, stock, id_categoria)
               VALUES (%s, %s, %s, %s) RETURNING *;""",
            (prod.nombre, prod.precio, prod.stock, prod.id_categoria)
        )
        conn.commit()
        return cur.fetchone()

@app.put("/productos/{id_producto}", tags=["CRUD Productos"])
def actualizar_producto(id_producto: int, prod: ProductoIn):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            """UPDATE productos
               SET nombre = %s, precio = %s, stock = %s, id_categoria = %s
               WHERE id_producto = %s RETURNING *;""",
            (prod.nombre, prod.precio, prod.stock, prod.id_categoria, id_producto)
        )
        actualizado = cur.fetchone()
        conn.commit()
        if not actualizado:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        return actualizado

@app.delete("/productos/{id_producto}", tags=["CRUD Productos"])
def eliminar_producto(id_producto: int):
    with get_connection() as conn, conn.cursor() as cur:
        try:
            cur.execute("DELETE FROM productos WHERE id_producto = %s RETURNING id_producto;", (id_producto,))
            borrado = cur.fetchone()
            conn.commit()
        except psycopg2.IntegrityError:
            raise HTTPException(status_code=400, detail="No se puede borrar: el producto tiene ventas registradas")
        if not borrado:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        return {"mensaje": f"Producto {id_producto} eliminado"}

# ==========================================
# LAS 10 CONSULTAS CLAVE
# ==========================================

def ejecutar_consulta(sql: str, params=None):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()

@app.get("/reportes/1-ticket/{id_venta}", tags=["10 Consultas Clave"])
def ticket_venta(id_venta: int):
    return ejecutar_consulta("""
        SELECT p.nombre AS producto, dv.cantidad, dv.precio_unitario, dv.subtotal
        FROM detalle_ventas dv
        JOIN productos p ON dv.id_producto = p.id_producto
        WHERE dv.id_venta = %s;
    """, (id_venta,))

@app.get("/reportes/2-ventas-hoy", tags=["10 Consultas Clave"])
def ventas_hoy():
    return ejecutar_consulta("""
        SELECT COUNT(id_venta) AS total_tickets, COALESCE(SUM(total), 0) AS ingresos_hoy
        FROM ventas WHERE DATE(fecha) = CURRENT_DATE;
    """)

@app.get("/reportes/3-top-productos", tags=["10 Consultas Clave"])
def top_productos():
    return ejecutar_consulta("""
        SELECT p.nombre, SUM(dv.cantidad) AS unidades_vendidas
        FROM detalle_ventas dv
        JOIN productos p ON dv.id_producto = p.id_producto
        GROUP BY p.nombre ORDER BY unidades_vendidas DESC LIMIT 5;
    """)

@app.get("/reportes/4-ingresos-categoria", tags=["10 Consultas Clave"])
def ingresos_categoria():
    return ejecutar_consulta("""
        SELECT c.nombre AS categoria, SUM(dv.subtotal) AS ingresos_totales
        FROM detalle_ventas dv
        JOIN productos p ON dv.id_producto = p.id_producto
        JOIN categorias c ON p.id_categoria = c.id_categoria
        GROUP BY c.nombre ORDER BY ingresos_totales DESC;
    """)

@app.get("/reportes/5-stock-bajo", tags=["10 Consultas Clave"])
def stock_bajo():
    return ejecutar_consulta("SELECT nombre, stock, precio FROM productos WHERE stock < 10 ORDER BY stock ASC;")

@app.get("/reportes/6-ventas-cajero", tags=["10 Consultas Clave"])
def ventas_cajero():
    return ejecutar_consulta("""
        SELECT u.nombre AS cajero, COUNT(v.id_venta) AS num_ventas, SUM(v.total) AS total_vendido
        FROM ventas v JOIN usuarios u ON v.id_usuario = u.id_usuario
        GROUP BY u.nombre ORDER BY total_vendido DESC;
    """)

@app.get("/reportes/7-ticket-promedio", tags=["10 Consultas Clave"])
def ticket_promedio():
    return ejecutar_consulta("SELECT ROUND(AVG(total), 2) AS ticket_promedio FROM ventas;")

@app.get("/reportes/8-metodo-pago", tags=["10 Consultas Clave"])
def metodo_pago():
    return ejecutar_consulta("""
        SELECT metodo_pago, COUNT(id_venta) AS cantidad_ventas, SUM(total) AS total_ingresos
        FROM ventas GROUP BY metodo_pago;
    """)

@app.get("/reportes/9-sin-ventas", tags=["10 Consultas Clave"])
def productos_sin_ventas():
    return ejecutar_consulta("""
        SELECT p.nombre, p.precio, p.stock
        FROM productos p LEFT JOIN detalle_ventas dv ON p.id_producto = dv.id_producto
        WHERE dv.id_detalle IS NULL;
    """)

@app.get("/reportes/10-ultimos-7-dias", tags=["10 Consultas Clave"])
def ventas_ultimos_7_dias():
    return ejecutar_consulta("""
        SELECT id_venta, fecha, total, metodo_pago FROM ventas
        WHERE fecha BETWEEN CURRENT_TIMESTAMP - INTERVAL '7 days' AND CURRENT_TIMESTAMP
        ORDER BY fecha DESC;
    """)
