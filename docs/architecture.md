# Arquitectura — BiblioTech API

## Descripción general

BiblioTech es una API REST que digitaliza el flujo principal de una biblioteca escolar: **catálogo de libros**, **usuarios**, **préstamos** y **devoluciones**. El sistema se organiza en capas: el cliente HTTP (navegador, Postman, otro backend) invoca endpoints FastAPI; los **routers** traducen HTTP a llamadas de servicio; los **servicios** aplican reglas de negocio y ejecutan SQL; **PostgreSQL** persiste el estado y aplica restricciones de integridad (claves foráneas, `UNIQUE`, índice único parcial para un solo préstamo activo por libro).

## Responsabilidades por bloque

| Bloque | Ubicación | Responsabilidad |
|--------|-----------|-----------------|
| Configuración | `app/config.py` | Variables de entorno (BD, CORS, API key, días de préstamo) con Pydantic Settings. |
| Entrada/salida HTTP | `app/routers/` | Rutas, métodos, códigos de estado, dependencias (`get_db`, `require_api_key`). |
| Validación | `app/schemas/` | Modelos Pydantic: cuerpos de request, modelos de respuesta, errores documentables. |
| Reglas de negocio | `app/services/` | Transacciones lógicas (préstamo/devolución), comprobaciones de disponibilidad, manejo de duplicados. |
| Conectividad BD | `app/deps.py`, `app/db_util.py` | Conexión PostgreSQL por request (MVP), helpers para filas como diccionario. |
| Errores homogéneos | `app/main.py`, `app/exceptions.py` | `BiblioHTTPException` y handlers para `{ "error": "..." }` y validación 422. |
| Contrato formal | `docs/openapi.yaml` | Especificación OpenAPI 3.0 revisable en Git y en [Swagger Editor](https://editor.swagger.io/). |

## Diagrama (Mermaid)

```mermaid
flowchart TB
  subgraph client [Cliente_HTTP]
    P[Postman_o_SPA]
  end
  subgraph api [FastAPI]
    R[Routers]
    S[Services]
    V[Pydantic_Schemas]
    R --> V
    R --> S
  end
  subgraph data [PostgreSQL]
    DB[(books_users_loans)]
  end
  P -->|JSON| R
  S -->|SQL| DB
```

## Decisión arquitectónica justificada

**Framework: FastAPI.** Se eligió FastAPI porque combina tres necesidades del curso en un solo stack: definición explícita de **request/response** con **Pydantic** (validación y tipado del cuerpo), generación automática de documentación **OpenAPI** en `/docs` y `/openapi.json`, y un modelo de dependencias claro para inyectar conexión a base de datos y políticas como la API key. Alternativas como Express son válidas, pero en Python FastAPI reduce la fricción entre “contrato documentado” y “código que lo cumple”.

**Persistencia: PostgreSQL en disco (no memoria).** Los datos deben sobrevivir reinicios del servidor y soportar concurrencia razonable en un entorno institucional. PostgreSQL permite expresar invariantes críticos en el esquema (por ejemplo, que no existan dos préstamos **activos** para el mismo libro mediante un índice único parcial), lo que complementa la lógica en `loans_service` y evita depender solo de reglas en aplicación.

**Cliente DB: pg8000 (implementación actual).** En entornos Windows 32-bit sin `libpq` instalado, el driver `psycopg` puede fallar al cargar. **pg8000** es un cliente PostgreSQL implementado en Python que evita esa dependencia nativa, manteniendo el mismo motor PostgreSQL y el mismo esquema SQL. La contrapartida es una conexión por request en el MVP (sin pool); para producción de alto tráfico se podría valorizar pool o un driver binario en un entorno x64 con `libpq`.
