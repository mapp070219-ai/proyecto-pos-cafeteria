-- 1. Ticket completo de una venta específica 
SELECT p.nombre AS producto, dv.cantidad, dv.precio_unitario, dv.subtotal
FROM detalle_ventas dv
JOIN productos p ON dv.id_producto = p.id_producto
WHERE dv.id_venta = 1;

-- 2. Ventas totales del día de hoy
SELECT COUNT(id_venta) AS total_tickets, COALESCE(SUM(total), 0) AS ingresos_hoy
FROM ventas
WHERE DATE(fecha) = CURRENT_DATE;

-- 3. Top 5 productos más vendidos
SELECT p.nombre, SUM(dv.cantidad) AS unidades_vendidas
FROM detalle_ventas dv
JOIN productos p ON dv.id_producto = p.id_producto
GROUP BY p.nombre
ORDER BY unidades_vendidas DESC
LIMIT 5;

-- 4. Ingresos totales por categoría
SELECT c.nombre AS categoria, SUM(dv.subtotal) AS ingresos_totales
FROM detalle_ventas dv
JOIN productos p ON dv.id_producto = p.id_producto
JOIN categorias c ON p.id_categoria = c.id_categoria
GROUP BY c.nombre
ORDER BY ingresos_totales DESC;

-- 5. Productos con stock bajo (menos de 10 unidades)
SELECT nombre, stock, precio
FROM productos
WHERE stock < 10
ORDER BY stock ASC;

-- 6. Ventas por empleado (cajero)
SELECT u.nombre AS cajero, COUNT(v.id_venta) AS num_ventas, SUM(v.total) AS total_vendido
FROM ventas v
JOIN usuarios u ON v.id_usuario = u.id_usuario
GROUP BY u.nombre
ORDER BY total_vendido DESC;

-- 7. Ticket promedio
-- Calcula cuánto gasta un cliente en promedio cada vez que compra.
SELECT ROUND(AVG(total), 2) AS ticket_promedio
FROM ventas;

-- 8. Ventas por método de pago
SELECT metodo_pago, COUNT(id_venta) AS cantidad_ventas, SUM(total) AS total_ingresos
FROM ventas
GROUP BY metodo_pago;

-- 9. Productos sin ventas registradas
SELECT p.nombre, p.precio, p.stock
FROM productos p
LEFT JOIN detalle_ventas dv ON p.id_producto = dv.id_producto
WHERE dv.id_detalle IS NULL;

-- 10. Ventas por rango de fechas (últimos 7 días)
SELECT id_venta, fecha, total, metodo_pago
FROM ventas
WHERE fecha BETWEEN CURRENT_TIMESTAMP - INTERVAL '7 days' AND CURRENT_TIMESTAMP
ORDER BY fecha DESC;