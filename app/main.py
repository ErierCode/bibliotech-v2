from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.exceptions import BiblioHTTPException
from app.routers import books, loans, users
from app.schemas.common import ErrorBody, ValidationErrorBody


@asynccontextmanager
async def lifespan(_app: FastAPI):
    yield
    from app.redis_util import close_redis_client

    close_redis_client()


app = FastAPI(
    title="BiblioTech API",
    description=(
        "API REST para gestión de biblioteca: libros, usuarios, préstamos y devoluciones. "
        "Contrato OpenAPI también en `docs/openapi.yaml`."
    ),
    version="1.0.0",
    lifespan=lifespan,
    responses={
        400: {"model": ErrorBody, "description": "Regla de negocio o solicitud inválida"},
        404: {"model": ErrorBody, "description": "Recurso no encontrado"},
        409: {"model": ErrorBody, "description": "Conflicto (duplicado)"},
        422: {"model": ValidationErrorBody, "description": "Validación Pydantic"},
    },
)

s = get_settings()
_origins = [o.strip() for o in s.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(BiblioHTTPException)
async def biblio_http_exception_handler(_request, exc: BiblioHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.error})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Error de validación",
            "detail": exc.errors(),
        },
    )


@app.get("/health", tags=["health"])
def health():
    return {"ok": True, "service": "bibliotech-api"}


app.include_router(books.router)
app.include_router(users.router)
app.include_router(loans.router)
