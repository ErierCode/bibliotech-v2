# Caché con Redis — BiblioTech API

## Endpoints que usan caché

| Endpoint | Método | Uso de Redis |
|----------|--------|--------------|
| `/books` | GET | **Sí** — listado de libros (opcionalmente filtrado por `q`). |

Los demás endpoints consultan o mutan datos sin pasar por esta capa de caché (excepto invalidación; ver abajo).

## Estrategia: cache-aside

1. El cliente llama a `GET /books?q=...`.
2. La API calcula la **versión de lista** (`biblio:books:list_epoch`) y una **clave de caché** que incluye esa versión y un hash de `q`.
3. Si existe valor en Redis → **cache hit**: se devuelve el JSON almacenado (cabecera `X-Cache: HIT`).
4. Si no existe → **cache miss**: se consulta PostgreSQL, se serializa la respuesta a JSON y se guarda en Redis con **TTL** (cabecera `X-Cache: MISS`).

La fuente de verdad sigue siendo **PostgreSQL**. Redis solo acelera lecturas repetidas del mismo listado dentro del TTL y la misma versión.

## Claves Redis

| Clave | Propósito |
|-------|-----------|
| `biblio:books:list_epoch` | Contador entero. Cada incremento invalida lógicamente todas las entradas de listado anteriores (nueva versión de clave). |
| `biblio:books:list:e{epoch}:{digest}` | Cuerpo JSON del array de libros para la búsqueda `q`. `digest` = MD5 en hexadecimal de `q` normalizado (trim; cadena vacía si no hay `q`). |

No se usan claves sin TTL: el valor del listado siempre se escribe con `SETEX` / expiración en segundos.

## TTL

- Variable de entorno: **`CACHE_TTL_SECONDS`** (por defecto **120** segundos).
- Toda escritura de listado en caché usa ese TTL. Las claves antiguas expiran solas aunque no se invalide el epoch.

## Cache hit vs cache miss

| Situación | Comportamiento |
|-----------|----------------|
| **Hit** | Redis devuelve el JSON; no se ejecuta `SELECT` de listado en esta petición. |
| **Miss** | Se ejecuta la consulta SQL en `books_service.list_books`, se guarda en Redis con TTL y se devuelve al cliente. |
| **Redis caído / error** | Se registra un warning en logs y se responde desde PostgreSQL (equivalente a miss sin escribir caché). |
| **Sin `REDIS_URL`** | Comportamiento como sin caché: siempre consulta a PostgreSQL. |

## Invalidación

Tras operaciones que cambian el catálogo visible en el listado, se ejecuta **`INCR biblio:books:list_epoch`**:

- `POST /books` (nuevo libro).
- `POST /loans` (cambia `status` del libro a *Prestado*).
- `POST /loans/{id}/return` (libro vuelve a *Disponible*).

Así las siguientes lecturas usan un `epoch` nuevo y no reutilizan JSON obsoleto (aunque entradas viejas puedan convivir en Redis hasta que expire su TTL).

## Riesgos y limitaciones

- **Consistencia eventual:** entre el commit en PostgreSQL y la próxima lectura puede haber una ventana donde el TTL aún sirva datos viejos si no hubo invalidación (no debería ocurrir en los flujos anteriores porque invalidamos en las mutaciones listadas).
- **Memoria:** muchas combinaciones distintas de `q` generan muchas claves distintas; todas tienen TTL para acotar el crecimiento.
- **Redis como dependencia opcional:** si Redis falla, la API sigue respondiendo desde la base de datos.
- **No se cachean** otros GET (`/users`, `/loans/active`, etc.) en esta iteración.
