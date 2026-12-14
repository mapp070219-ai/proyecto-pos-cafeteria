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
