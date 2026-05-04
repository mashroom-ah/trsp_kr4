import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from .exceptions import customExceptionA, customExceptionB
from .models import ErrorResponse


# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


app = FastAPI(
    title="Custom Error Handling API",
    description="API с пользовательской обработкой ошибок",
    version="1.0.0"
)

# ============================================================================
# ОБРАБОТЧИКИ ИСКЛЮЧЕНИЙ (Exception Handlers)
# ============================================================================

@app.exception_handler(customExceptionA)
async def handle_custom_exception_a(request: Request, exc: customExceptionA) -> JSONResponse:
    """
    Обработчик для customExceptionA.
    Перехватывает исключения типа A и возвращает форматированный ответ об ошибке.
    """
    # Логируем ошибку
    logger.error(f"Exception A occurred: {exc.detail} | Message: {exc.message}")

    # Создаём объект ошибки согласно модели Pydantic
    error = jsonable_encoder(ErrorResponse(
        status_code=exc.status_code,
        error_message=exc.message,
        error_details=exc.detail
    ))

    return JSONResponse(status_code=exc.status_code, content=error)


@app.exception_handler(customExceptionB)
async def handle_custom_exception_b(request: Request, exc: customExceptionB) -> JSONResponse:
    """
    Обработчик для customExceptionB.
    Перехватывает исключения типа B и возвращает форматированный ответ об ошибке.
    """
    # Логируем ошибку
    logger.error(f"Exception B occurred: {exc.detail} | Message: {exc.message}")

    # Создаём объект ошибки согласно модели Pydantic
    error = jsonable_encoder(ErrorResponse(
        status_code=exc.status_code,
        error_message=exc.message,
        error_details=exc.detail
    ))

    return JSONResponse(status_code=exc.status_code, content=error)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Глобальный обработчик исключений.
    Перехватывает все необработанные исключения и возвращает общее сообщение об ошибке.
    """
    logger.error(f"Unhandled exception: {type(exc).__name__} - {str(exc)}")

    error = jsonable_encoder(ErrorResponse(
        status_code=500,
        error_message="Internal Server Error",
        error_details="An unexpected error occurred. Please contact support."
    ))

    return JSONResponse(status_code=500, content=error)


# ============================================================================
# КОНЕЧНЫЕ ТОЧКИ API (Endpoints)
# ============================================================================

@app.get(
    "/api/validation",
    status_code=status.HTTP_200_OK,
    summary="Validating User Input",
    description="Конечная точка для проверки валидности пользовательского ввода. "
                "Вызывает customExceptionA если пользователь == 0.",
    responses={
        status.HTTP_200_OK: {
            'description': 'Успешная валидация',
            'content': {'application/json': {'example': {'message': 'Input is valid'}}}
        },
        status.HTTP_400_BAD_REQUEST: {
            'model': ErrorResponse,
            'description': 'Ошибка валидации (Exception A)'
        }
    }
)
async def validate_user(user_id: int):
    """
    Проверяет, что user_id не равен 0.
    Если user_id == 0, вызывает customExceptionA.
    """
    logger.info(f"Validating user with ID: {user_id}")

    if user_id == 0:
        logger.warning(f"Validation failed: user_id cannot be 0")
        raise customExceptionA(
            detail="User ID cannot be zero",
            message="Invalid input: user_id must be a non-zero number"
        )

    logger.info(f"User {user_id} validation successful")
    return {"message": "Input is valid", "user_id": user_id}


@app.get(
    "/api/resource/{resource_id}",
    status_code=status.HTTP_200_OK,
    summary="Get Resource by ID",
    description="Конечная точка для получения ресурса по ID. "
                "Вызывает customExceptionB если resource_id не существует (например, == -1).",
    responses={
        status.HTTP_200_OK: {
            'description': 'Ресурс успешно найден',
            'content': {'application/json': {'example': {'resource_id': 1, 'name': 'Resource'}}}
        },
        status.HTTP_404_NOT_FOUND: {
            'model': ErrorResponse,
            'description': 'Ресурс не найден (Exception B)'
        }
    }
)
async def get_resource(resource_id: int):
    """
    Получает ресурс по ID.
    Если resource_id == -1, вызывает customExceptionB (ресурс не найден).
    """
    logger.info(f"Attempting to get resource with ID: {resource_id}")

    if resource_id == -1:
        logger.warning(f"Resource not found: resource_id={resource_id}")
        raise customExceptionB(
            detail=f"Resource with ID {resource_id} does not exist",
            message="The requested resource was not found in the database"
        )

    logger.info(f"Resource {resource_id} retrieved successfully")
    return {"resource_id": resource_id, "name": f"Resource_{resource_id}"}
