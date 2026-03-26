# BiblioTech System (FastAPI)

API REST del MVP BiblioTech: libros, usuarios, préstamos y devoluciones, con **validación Pydantic**, documentación **OpenAPI** y arquitectura descrita en [`docs/architecture.md`](docs/architecture.md).

- **Contrato OpenAPI (YAML):** [`docs/openapi.yaml`](docs/openapi.yaml) — revisable en [Swagger Editor](https://editor.swagger.io/).
- **OpenAPI Initiative:** [openapis.org](https://www.openapis.org/)
- **FastAPI:** [fastapi.tiangolo.com](https://fastapi.tiangolo.com/)
- **Contexto de negocio / Jira:** [tablero BTECH](https://inventario-erick-umg.atlassian.net/jira/software/projects/BTECH/boards/1)
- Requisitos funcionales en el repo padre: [`requirements.md`](../requirements.md), [`system-brief.md`](../system-brief.md)

## Requisitos

- Python 3.11+ (recomendado **64-bit** si más adelante usás `psycopg` con binarios).
- PostgreSQL 14+

## Instalación

```bash
cd bibliotechSystem
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
copy .env.example .env          # o cp; editar credenciales
```

### Base de datos

```bash
createdb bibliotech
psql -U postgres -d bibliotech -f db/schema.sql
```

(Ejecutá `psql` desde la carpeta del proyecto o indicá la ruta completa a `db/schema.sql`.)

## Ejecutar la API

```bash
# Desde bibliotechSystem (con venv activado)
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
| GET | `/books?q=` | — |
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
bibliotechSystem/
  app/
    main.py
    config.py
    deps.py
    db_util.py
    exceptions.py
    security.py
    routers/
    schemas/
    services/
  db/schema.sql
  docs/
    openapi.yaml
    architecture.md
  requirements.txt
  README.md
```

## Licencia

MIT
