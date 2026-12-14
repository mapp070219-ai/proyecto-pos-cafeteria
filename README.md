# Sistema POS para Cafetería (PostgreSQL + FastAPI + Docker)

Proyecto de base de datos relacional y API REST contenerizada para gestionar el punto de venta (POS) de una cafetería. Permite administrar productos (CRUD), registrar ventas y consultar reportes clave de negocio en tiempo real.

## Tecnologías Utilizadas
* **Base de Datos:** PostgreSQL 16
* **Backend / API:** Python 3.11 + FastAPI + psycopg2
* **Contenedores:** Docker y Docker Compose



## Estructura del Proyecto

```text
proyecto-pos/
├── docker-compose.yml       
├── README.md                # Documentación del proyecto
├── db/
│   ├── init.sql            
│   └── consultas.sql       
└── api/
    ├── Dockerfile           
    ├── requirements.txt     
    └── main.py             
```


## Diagrama Entidad-Relación (E-R)

```mermaid
erDiagram
    USUARIOS ||--o{ VENTAS : "registra"
    CATEGORIAS ||--o{ PRODUCTOS : "clasifica"
    VENTAS ||--|{ DETALLE_VENTAS : "contiene"
    PRODUCTOS ||--o{ DETALLE_VENTAS : "incluido_en"

    USUARIOS {
        int id_usuario PK
        varchar nombre
        varchar email
        varchar rol
    }

    CATEGORIAS {
        int id_categoria PK
        varchar nombre
        text descripcion
    }

    PRODUCTOS {
        int id_producto PK
        varchar nombre
        decimal precio
        int stock
        int id_categoria FK
    }

    VENTAS {
        int id_venta PK
        timestamp fecha
        decimal total
        varchar metodo_pago
        int id_usuario FK
    }

    DETALLE_VENTAS {
        int id_detalle PK
        int id_venta FK
        int id_producto FK
        int cantidad
        decimal precio_unitario
        decimal subtotal
    }
```

## Definición de Tipos de Datos por Tabla (Diccionario de Datos)

### 1. Tabla `usuarios`
Almacena la información de los empleados y administradores del sistema.

| Columna | Tipo de Dato (PostgreSQL) | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_usuario` | `SERIAL` (`INT`) | `PRIMARY KEY` | Identificador único autoincremental del usuario. |
| `nombre` | `VARCHAR(100)` | `NOT NULL` | Nombre completo del empleado. |
| `email` | `VARCHAR(100)` | `UNIQUE`, `NOT NULL` | Correo electrónico único para acceso/contacto. |
| `rol` | `VARCHAR(30)` | `NOT NULL` | Perfil del usuario (ej. `admin`, `cajero`). |

### 2. Tabla `categorias`
Clasifica los productos ofrecidos en la cafetería.

| Columna | Tipo de Dato (PostgreSQL) | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_categoria` | `SERIAL` (`INT`) | `PRIMARY KEY` | Identificador único autoincremental de la categoría. |
| `nombre` | `VARCHAR(50)` | `NOT NULL` | Nombre de la categoría (ej. Bebidas Calientes, Postres). |
| `descripcion` | `TEXT` | — | Descripción detallada de los productos que agrupa. |

### 3. Tabla `productos`
Catálogo de artículos disponibles para la venta e inventario actual.

| Columna | Tipo de Dato (PostgreSQL) | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_producto` | `SERIAL` (`INT`) | `PRIMARY KEY` | Identificador único autoincremental del producto. |
| `nombre` | `VARCHAR(100)` | `NOT NULL` | Nombre comercial del producto. |
| `precio` | `DECIMAL(10, 2)` | `NOT NULL` | Precio unitario de venta (hasta 10 dígitos, 2 decimales). |
| `stock` | `INT` | `NOT NULL` | Cantidad de unidades disponibles en inventario. |
| `id_categoria` | `INT` | `NOT NULL`, `FOREIGN KEY` | Referencia a `categorias(id_categoria)`. |

### 4. Tabla `ventas`
Encabezado de cada ticket o transacción realizada en caja.

| Columna | Tipo de Dato (PostgreSQL) | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_venta` | `SERIAL` (`INT`) | `PRIMARY KEY` | Identificador único autoincremental del ticket de venta. |
| `fecha` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Fecha y hora exacta en que se registró la venta. |
| `total` | `DECIMAL(10, 2)` | `NOT NULL` | Monto total cobrado en la transacción. |
| `metodo_pago` | `VARCHAR(30)` | `NOT NULL` | Forma de pago utilizada (`efectivo`, `tarjeta`, `transferencia`). |
| `id_usuario` | `INT` | `NOT NULL`, `FOREIGN KEY` | Referencia al cajero en `usuarios(id_usuario)`. |

### 5. Tabla `detalle_ventas`
Tabla intermedia que desglosa los productos incluidos en cada venta (resuelve la relación $N:M$).

| Columna | Tipo de Dato (PostgreSQL) | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id_detalle` | `SERIAL` (`INT`) | `PRIMARY KEY` | Identificador único autoincremental del renglón. |
| `id_venta` | `INT` | `NOT NULL`, `FOREIGN KEY` | Referencia al ticket en `ventas(id_venta)`. |
| `id_producto` | `INT` | `NOT NULL`, `FOREIGN KEY` | Referencia al artículo en `productos(id_producto)`. |
| `cantidad` | `INT` | `NOT NULL` | Número de unidades compradas de ese producto. |
| `precio_unitario` | `DECIMAL(10, 2)` | `NOT NULL` | Precio histórico del producto al momento de la venta. |
| `subtotal` | `DECIMAL(10, 2)` | `NOT NULL` | Resultado de `cantidad * precio_unitario`. |

### Decisiones de diseño
* **`detalle_ventas`** resuelve la relación muchos-a-muchos ($N:M$) entre `ventas` y `productos`, permitiendo que un solo ticket incluya varios productos y guardando el `precio_unitario` histórico del momento de la venta.


## Cómo ejecutar el proyecto

### Requisitos previos
* Tener instalado [Docker](https://docs.docker.com/get-docker/) y Docker Compose.

### Pasos de instalación
1. Clona este repositorio y entra a la carpeta:
   ```bash
   git clone <URL_DE_TU_REPOSITORIO>
   cd proyecto-pos
   ```
2. Construye y levanta los contenedores (PostgreSQL + FastAPI):
   ```bash
   docker compose up --build -d
   ```
3. Verifica que ambos contenedores estén corriendo:
   ```bash
   docker ps
   ```
4. Abre la documentación interactiva de la API en tu navegador:
   👉 **http://localhost:8000/docs**

*(Para detener y limpiar todo, ejecuta `docker compose down -v`).*


## Endpoints de la API

### CRUD de Productos
| Método | Ruta | Descripción |
| :--- | :--- | :--- |
| `GET` | `/productos` | Lista todos los productos |
| `POST` | `/productos` | Crea un nuevo producto |
| `PUT` | `/productos/{id_producto}` | Actualiza nombre, precio, stock o categoría |
| `DELETE` | `/productos/{id_producto}` | Elimina un producto (si no tiene ventas asociadas) |

### 10 Consultas Clave (Reportes)
| # | Ruta | Descripción |
| :--- | :--- | :--- |
| 1 | `GET /reportes/1-ticket/{id_venta}` | Detalle completo de un ticket de venta |
| 2 | `GET /reportes/2-ventas-hoy` | Total de tickets e ingresos del día actual |
| 3 | `GET /reportes/3-top-productos` | Top 5 productos más vendidos |
| 4 | `GET /reportes/4-ingresos-categoria` | Ingresos totales agrupados por categoría |
| 5 | `GET /reportes/5-stock-bajo` | Productos con menos de 10 unidades en inventario |
| 6 | `GET /reportes/6-ventas-cajero` | Total de ventas e ingresos por empleado |
| 7 | `GET /reportes/7-ticket-promedio` | Gasto promedio por venta |
| 8 | `GET /reportes/8-metodo-pago` | Desglose de ingresos por método de pago |
| 9 | `GET /reportes/9-sin-ventas` | Productos que aún no tienen ventas registradas |
| 10 | `GET /reportes/10-ultimos-7-dias` | Historial de ventas de los últimos 7 días |


## Integrantes del Equipo
* Martínez Pérez Perla Nayelli
