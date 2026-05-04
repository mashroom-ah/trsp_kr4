from pydantic import BaseModel


class ErrorResponse(BaseModel):
    """
    Единая модель ответа для всех ошибок приложения.
    Обеспечивает согласованное форматирование ошибок во всём приложении.
    """
    status_code: int
    error_message: str
    error_details: str


class exceptionA(BaseModel):
    """Модель для специфичных ошибок типа A"""
    detail: str


class exceptionB(BaseModel):
    """Модель для специфичных ошибок типа B"""
    detail: str
