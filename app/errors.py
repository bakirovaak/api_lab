"""Единая обработка ошибок: все ответы с ошибкой имеют один формат.

{"error": {"status": 404, "title": "Not Found", "message": "...", "path": "/api/..."}}
"""
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class UpstreamError(Exception):
    """Внешний сервис (поставщик) вернул ошибку -> 502 Bad Gateway."""


class UpstreamTimeout(Exception):
    """Внешний сервис (поставщик) не ответил вовремя -> 504 Gateway Timeout."""


def _body(status: int, message, path: str, details=None) -> dict:
    err = {
        "status": status,
        "title": HTTPStatus(status).phrase,
        "message": message,
        "path": path,
    }
    if details is not None:
        err["details"] = details
    return {"error": err}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def http_exc(request: Request, exc: StarletteHTTPException):
        # 400, 404, 405 и т.д.
        return JSONResponse(_body(exc.status_code, exc.detail, request.url.path), status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_exc(request: Request, exc: RequestValidationError):
        details = [
            {"field": ".".join(str(x) for x in e["loc"][1:]) or str(e["loc"][0]), "problem": e["msg"]}
            for e in exc.errors()
        ]
        return JSONResponse(
            _body(422, "Некорректные входные данные", request.url.path, jsonable_encoder(details)),
            status_code=422,
        )

    @app.exception_handler(UpstreamError)
    async def upstream_exc(request: Request, exc: UpstreamError):
        return JSONResponse(_body(502, f"Сервис поставщика вернул ошибку: {exc}", request.url.path), status_code=502)

    @app.exception_handler(UpstreamTimeout)
    async def timeout_exc(request: Request, exc: UpstreamTimeout):
        return JSONResponse(_body(504, "Сервис поставщика не ответил вовремя", request.url.path), status_code=504)

    @app.exception_handler(Exception)
    async def unhandled_exc(request: Request, exc: Exception):
        # Любая непредвиденная ошибка -> 500, без утечки внутренностей наружу
        return JSONResponse(_body(500, "Внутренняя ошибка сервера", request.url.path), status_code=500)
