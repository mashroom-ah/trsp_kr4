from fastapi import HTTPException


class customExceptionA(HTTPException):
    def __init__(self, detail: str = "Custom Exception A occurred",
                 message: str = "An error occurred in the application"):
        super().__init__(status_code=400, detail=detail)
        self.message = message


class customExceptionB(HTTPException):
    def __init__(self, detail: str = "Custom Exception B occurred",
                 message: str = "The requested resource was not found"):
        super().__init__(status_code=404, detail=detail)
        self.message = message
