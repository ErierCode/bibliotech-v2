class BiblioHTTPException(Exception):
    """Excepción de dominio HTTP con cuerpo JSON { \"error\": str }."""

    def __init__(self, status_code: int, error: str) -> None:
        self.status_code = status_code
        self.error = error
        super().__init__(error)
