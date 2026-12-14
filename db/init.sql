CREATE TABLE usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    rol VARCHAR(20) NOT NULL
);

CREATE TABLE categorias (
    id_categoria SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    descripcion Varchar(200)
);

CREATE TABLE productos (
    id_producto SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    precio DECIMAL(10, 2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    id_categoria INT NOT NULL REFERENCES categorias(id_categoria)
);

CREATE TABLE ventas (
    id_venta SERIAL PRIMARY KEY,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total DECIMAL(10, 2) NOT NULL,
    metodo_pago VARCHAR(30) NOT NULL,
    id_usuario INT NOT NULL REFERENCES usuarios(id_usuario)
);

CREATE TABLE detalle_ventas (
    id_detalle SERIAL PRIMARY KEY,
    id_venta INT NOT NULL REFERENCES ventas(id_venta),
    id_producto INT NOT NULL REFERENCES productos(id_producto),
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10, 2) NOT NULL,
    subtotal DECIMAL(10, 2) NOT NULL
);

-- =============DATOS DE PRUEBA=================
INSERT INTO usuarios (nombre, email, rol) VALUES
('Ana Lopez', 'ana@cafeteria.com', 'admin'),
('Carlos Ruiz', 'carlos@cafeteria.com', 'cajero'),
('Sofía Mendez', 'sofia@cafeteria.com', 'cajero');

INSERT INTO categorias (nombre, descripcion) VALUES
('Bebidas Calientes', 'Cafés, tés e infusiones calientes'),
('Bebidas Frías', 'Frappes, cafés helados y smoothies'),
('Postres', 'Pasteles, galletas y pan dulce');

INSERT INTO productos (nombre, precio, stock, id_categoria) VALUES 
('Café Americano', 45.00, 50, 1),
('Capuchino', 60.00, 20, 1),
('Frappé de Moka', 75.00, 8, 2),
('Pastel de Chocolate', 65.00, 5, 3),
('Galleta de Avena', 30.00, 25, 3),
('Té Matcha Helado', 70.00, 15, 2);

INSERT INTO ventas (fecha, total, metodo_pago, id_usuario) VALUES
(CURRENT_TIMESTAMP, 155.00, 'efectivo', 2),
(CURRENT_TIMESTAMP, 135.00, 'tarjeta', 3),
(CURRENT_TIMESTAMP  - INTERVAL '1 day', 120.00, 'tarjeta', 2),
(CURRENT_TIMESTAMP - INTERVAL '2 days', 90.00, 'transferencia', 3);

INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal) VALUES
(1, 1, 2, 45.00, 90.00),
(1, 4, 1, 65.00, 65.00),
(2, 2, 1, 60.00, 60.00),
(2, 3, 1, 75.00, 75.00),
(3, 2, 2, 60.00, 120.00),
(4, 5, 3, 30.00, 90.00);