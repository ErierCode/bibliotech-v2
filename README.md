# BiblioTech System (FastAPI)

API REST del MVP BiblioTech: libros, usuarios, préstamos y devoluciones, con **validación Pydantic**, documentación **OpenAPI**, **caché Redis** en `GET /books` y arquitectura en [`docs/architecture.md`](docs/architecture.md).

- **Caché (Redis):** [`docs/cache.md`](docs/cache.md)
- **Requisitos / backlog:** [`docs/requirements.md`](docs/requirements.md)
- **System Brief:** [`docs/system-brief.md`](docs/system-brief.md)
- **Contrato OpenAPI (YAML):** [`docs/openapi.yaml`](docs/openapi.yaml) — revisable en [Swagger Editor](https://editor.swagger.io/).
- **FastAPI:** [fastapi.tiangolo.com](https://fastapi.tiangolo.com/)
- **Tablero Jira:** [BTECH](https://inventario-erick-umg.atlassian.net/jira/software/projects/BTECH/boards/1)

## Docker Compose (API + Redis + PostgreSQL)

Requisitos: [Docker](https://docs.docker.com/get-docker/) y Docker Compose v2.

Desde la carpeta del proyecto:

```bash
docker compose up --build
```

- **API:** http://127.0.0.1:8000 — Swagger: http://127.0.0.1:8000/docs  
- **Redis:** puerto `6379` del host.  
- **PostgreSQL:** puerto host **`5433`** (mapeado al 5432 del contenedor) para evitar choque con un Postgres local.

Variables relevantes en Compose: `REDIS_URL=redis://redis:6379/0`, `CACHE_TTL_SECONDS`, credenciales `postgres/postgres` y base `bibliotech`.

### Probar caché

Dos peticiones seguidas a `GET /books` deben devolver `X-Cache: MISS` y luego `X-Cache: HIT` si Redis está activo.

## Requisitos (desarrollo local sin Docker)

- Python 3.11+ (recomendado **64-bit**).
- PostgreSQL 14+
- Redis (opcional; sin `REDIS_URL` la API no usa caché)

## Instalación

```bash
cd bibliotech-v2
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
copy .env.example .env          # o cp; editar credenciales
# Opcional: REDIS_URL=redis://localhost:6379/0
```

### Base de datos

```bash
createdb bibliotech
psql -U postgres -d bibliotech -f db/schema.sql
```

(Ejecutá `psql` desde la carpeta del proyecto o indicá la ruta completa a `db/schema.sql`.)

## Ejecutar la API

```bash
# Desde bibliotech-v2 (con venv activado)
uvicorn app.main:app --reload --port 8000
```

- **Swagger UI:** http://127.0.0.1:8000/docs  
- **ReDoc:** http://127.0.0.1:8000/redoc  
- **OpenAPI JSON generado:** http://127.0.0.1:8000/openapi.json  

Para exportar el JSON a archivo (opcional):

```bash
curl -s http://127.0.0.1:8000/openapi.json -o docs/openapi-from-server.json
```

El archivo curricular versionado es **`docs/openapi.yaml`**; debe mantenerse alineado con las rutas reales.

## Redis y cabecera `X-Cache`

Si configurás `REDIS_URL`, el listado `GET /books` usa **cache-aside** con TTL (`CACHE_TTL_SECONDS`, por defecto 120). La respuesta incluye:

- `X-Cache: HIT` — datos servidos desde Redis.
- `X-Cache: MISS` — consulta a PostgreSQL y (si Redis responde) escritura en caché.

Detalle de claves y riesgos: [`docs/cache.md`](docs/cache.md).

## Cliente PostgreSQL (`pg8000`)

Este proyecto usa **[pg8000](https://github.com/tlocke/pg8000)** (cliente en Python puro) para evitar depender de **libpq** en entornos Windows donde `psycopg` no carga. El esquema SQL y la lógica son los mismos que con otros drivers.

## Autenticación (mutaciones)

Si `BIBLIOTECH_API_KEY` tiene valor en `.env`, las operaciones **POST** y **PATCH** exigen:

```http
Authorization: Bearer <misma_clave>
```

Si la variable está **vacía**, no se exige cabecera (solo para desarrollo).

## Endpoints (resumen)

| Método | Ruta | Auth mutación |
|--------|------|----------------|
| GET | `/health` | — |
| GET | `/books?q=` | — (caché Redis si hay `REDIS_URL`) |
| POST | `/books` | Bearer si hay API key |
| GET | `/users` | — |
| POST | `/users` | Bearer si hay API key |
| PATCH | `/users/{id}` | Bearer si hay API key |
| POST | `/loans` | Bearer si hay API key |
| GET | `/loans/active` | — |
| POST | `/loans/{id}/return` | Bearer si hay API key |

## Ejemplos de respuestas (requisito de documentación)

### Respuesta exitosa (201 — crear libro)

```json
{
  "id": 1,
  "title": "Clean Code",
  "author": "Robert C. Martin",
  "code": "ISBN-978-0132350884",
  "status": "Disponible"
}
```

### Error 400 (regla de negocio — segundo préstamo del mismo libro)

```json
{
  "error": "El libro no está disponible"
}
```

### Error 404 (recurso inexistente)

```json
{
  "error": "Libro no encontrado"
}
```

### Error 422 (validación Pydantic — cuerpo inválido)

```json
{
  "error": "Error de validación",
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "title"],
      "msg": "Field required"
    }
  ]
}
```

## Flujo de prueba manual

1. `POST /books` → crear libro  
2. `POST /users` → crear usuario  
3. `POST /loans` con `user_id` y `book_id`  
4. Repetir `POST /loans` con el mismo libro → **400** `El libro no está disponible`  
5. `POST /loans/{id}/return`  
6. `POST /loans` otra vez → **201** OK  

## Estructura

```
bibliotech-v2/
  app/
    main.py
    config.py
    deps.py
    redis_util.py
    books_cache.py
    ...
  db/schema.sql
  docs/
    openapi.yaml
    architecture.md
    cache.md
    system-brief.md
    requirements.md
  Dockerfile
  docker-compose.yml
  requirements.txt
  README.md
```

## Licencia

MIT
