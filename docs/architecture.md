# Arquitectura — BiblioTech API (v2)

## Descripción general

BiblioTech es una API REST que digitaliza el flujo principal de una biblioteca escolar: **catálogo de libros**, **usuarios**, **préstamos** y **devoluciones**. El sistema se organiza en capas: el cliente HTTP invoca endpoints FastAPI; los **routers** traducen HTTP a llamadas de servicio; los **servicios** aplican reglas de negocio y ejecutan SQL; **PostgreSQL** persiste el estado; **Redis** actúa como **caché de lectura** para el listado de libros (patrón cache-aside).

## Dónde entra Redis

Redis se sitúa **entre** la capa HTTP y PostgreSQL **solo para** `GET /books`: acelera respuestas repetidas almacenando el resultado serializado (JSON) con TTL. No sustituye a la base de datos: ante fallo de Redis o cache miss, la consulta se resuelve en PostgreSQL.

## Responsabilidad de Redis

| Rol | Descripción |
|-----|-------------|
| **Caché de lectura** | Almacenar temporalmente listados de libros ya calculados, con expiración (TTL). |
| **Coordinación de invalidación** | Contador `biblio:books:list_epoch` para invalidar versiones anteriores del listado tras crear libros o cambiar estado por préstamos/devoluciones. |
| **No es fuente de verdad** | Los datos autoritativos siguen en PostgreSQL. |

## Responsabilidades por bloque

| Bloque | Ubicación | Responsabilidad |
|--------|-----------|-----------------|
| Configuración | `app/config.py` | Variables de entorno (BD, CORS, API key, Redis, TTL de caché). |
| Caché listado libros | `app/books_cache.py` | Cache-aside, claves, TTL, invalidación por epoch. |
| Cliente Redis | `app/redis_util.py` | Cliente singleton (sync) cuando `REDIS_URL` está definida. |
| Entrada/salida HTTP | `app/routers/` | Rutas, cabecera `X-Cache` en `GET /books`. |
| Reglas de negocio | `app/services/` | SQL y transacciones. |
| Conectividad BD | `app/deps.py`, `app/db_util.py` | Conexión PostgreSQL por request (MVP). |

## Diagrama (Mermaid)

```mermaid
flowchart TB
  subgraph client [Cliente_HTTP]
    P[Postman_o_SPA]
  end
  subgraph api [FastAPI]
    R[Routers]
    C[books_cache]
    S[Services]
    V[Pydantic_Schemas]
    R --> V
    R --> C
    R --> S
    C --> S
  end
  subgraph cache [Redis]
    RD[(listado_y_epoch)]
  end
  subgraph data [PostgreSQL]
    DB[(books_users_loans)]
  end
  P -->|JSON| R
  C -->|GET_SETEX_INCR| RD
  S -->|SQL| DB
```

## Decisiones destacadas

- **FastAPI + Pydantic:** contrato explícito y documentación OpenAPI automática.
- **PostgreSQL:** persistencia y restricciones de integridad.
- **Redis:** opcional en desarrollo local (`REDIS_URL` vacía); obligatorio en el entorno Docker Compose descrito en el README.
- **pg8000:** cliente PostgreSQL en Python puro, útil en entornos sin `libpq`.
