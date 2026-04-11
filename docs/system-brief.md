# System Brief v1 — BiblioTech

## 1) Nombre del sistema

BiblioTech — Sistema de Gestión de Biblioteca (API v2).

## 2) Problema que resuelve (resumen)

La biblioteca gestiona libros y préstamos de forma manual o con archivos dispersos, lo que genera errores de disponibilidad, pérdida de información y falta de trazabilidad sobre préstamos activos. BiblioTech digitaliza el control de libros, usuarios y préstamos mediante una API REST y una base PostgreSQL, con caché Redis en consultas frecuentes de listado.

## 3) Usuarios / Stakeholders

- Bibliotecario (operación principal)
- Estudiantes
- Administración del centro educativo
- Equipo de TI / soporte

## 4) Objetivos de éxito (indicativos)

- Reducir tiempo de registro de préstamo.
- Disminuir errores de registro con validaciones.
- Visibilidad del inventario y de préstamos activos.
- Tiempos de respuesta mejorados en listados mediante caché (Redis).

## 5) Alcance (incluye)

- Registro y gestión de libros y usuarios.
- Préstamos y devoluciones.
- Consulta de disponibilidad vía API.
- Reporte de préstamos activos.
- Caché de lectura para `GET /books` con Redis (entorno Docker).

## 6) No alcance

- Integración con sistemas externos de bibliotecas.
- App móvil nativa.
- Multas automáticas.
- Notificaciones por correo/SMS (salvo extensión futura).
- Venta de libros o pagos en línea.

## 7) Diagrama de contexto (Mermaid)

```mermaid
flowchart LR
  Bibliotecario[Bibliotecario] -->|REST| API[BiblioTech_API]
  Estudiante[Estudiante] -->|REST| API
  Admin[Administracion] -->|REST| API
  API --> PG[(PostgreSQL)]
  API --> Redis[(Redis_cache)]
```
