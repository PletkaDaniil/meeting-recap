from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    """
        Базовая ошибка, текст которой можно показать пользователю
    """
    status_code = 500
    detail = "Что-то пошло не так. Попробуйте еще раз"

    def __init__(self, detail: str | None = None):
        self.detail = detail or self.detail
        super().__init__(self.detail)


# -------------------------------------------------- 
# Ошибки при обращении к LLM 
# --------------------------------------------------


class LLMError(AppError):
    status_code = 502
    detail = "Не удалось обработать текст. Попробуйте еще раз"


class LLMTimeoutError(LLMError):
    status_code = 504
    detail = "Модель отвечает слишком долго. Попробуйте еще раз"


class LLMRateLimitError(LLMError):
    status_code = 429
    detail = "Слишком много запросов. Подождите минуту и повторите"


# -------------------------------------------------- 
# Обработчик наших ошибок 
# --------------------------------------------------


async def app_error_handler(
    request: Request, error: AppError
) -> JSONResponse:
    return JSONResponse(status_code=error.status_code, content={"detail": error.detail})


# -------------------------------------------------- 
# Проверяем входные данные и формируем сообщение об ошибке
# --------------------------------------------------


async def validation_error_handler(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    first = error.errors()[0]
    if first["type"] == "value_error":
        detail = str(first["ctx"]["error"])
    else:
        detail = "Некорректный запрос"
    return JSONResponse(status_code=422, content={"detail": detail})


# --------------------------------------------------


def register_error_handlers(app: FastAPI) -> None:
    """Регистрируем обработчики ошибок"""
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
