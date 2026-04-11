# Requerimientos y backlog — BiblioTech API v2

## Tablero / Backlog

**Herramienta:** Jira  

**Enlace:** [https://inventario-erick-umg.atlassian.net/jira/software/projects/BTECH/boards/1](https://inventario-erick-umg.atlassian.net/jira/software/projects/BTECH/boards/1)

---

## Historias (resumen)

| # | Historia | Prioridad |
|---|----------|-----------|
| US-01 | Registrar libros en el catálogo | Must |
| US-02 | Registrar y actualizar usuarios | Must |
| US-03 | Crear préstamo de libro | Must |
| US-04 | Registrar devolución de libro | Must |
| US-05 | Consultar disponibilidad de libros | Should |
| US-06 | Generar reporte de préstamos activos | Should |
| US-07 | Editar y dar de baja libros | Could |
| US-08 | Consultar disponibilidad como estudiante | Could |
| US-09 | **Capa de caché Redis y despliegue Docker Compose (performance)** | Must (evolución v2) |

La historia **US-09** cubre: contenedores API + Redis (+ PostgreSQL en Compose), `GET /books` con cache-aside y TTL, documentación en [`cache.md`](cache.md) y tablero actualizado.

**Issue Jira:** [BTECH-9](https://inventario-erick-umg.atlassian.net/browse/BTECH-9) (Done).

---

## Criterios Given/When/Then — dos historias Must (referencia)

### US-03 — Crear préstamo

- **Given** el bibliotecario autenticado y el libro disponible — **When** confirma préstamo — **Then** el libro pasa a *Prestado*.
- **Given** un préstamo — **When** el libro no está disponible — **Then** error 400.

### US-04 — Devolución

- **Given** préstamo activo — **When** se registra devolución — **Then** préstamo cerrado y libro *Disponible*.

---

## MVP rationale (v1)

El MVP original priorizó el flujo completo préstamo/devolución con PostgreSQL. La **v2** añade Redis y Docker para acercar el sistema a un entorno real: misma lógica de negocio, con caché en lecturas calientes e infraestructura reproducible con un solo comando.
