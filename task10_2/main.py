from fastapi import FastAPI
from fastapi.exception_handlers import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from models import User

app = FastAPI()


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "message": "Please check the data you sent",
            "body": exc.body}
    )

@app.post("/user")
def create_user(user: User):
    return {"message": "User data is valid", "user": user}


# Tests
if __name__ == "__main__":
    client = TestClient(app)

    # Valid user
    response = client.post("/user", json={
        "username": "john_doe",
        "age": 25,
        "email": "john@example.com",
        "password": "securepass123",
        "phone": "+1234567890"
    })
    print("Valid user:", response.status_code, response.json())

    # Invalid age (18 is not > 18)
    response = client.post("/user", json={
        "username": "jane_doe",
        "age": 18,
        "email": "jane@example.com",
        "password": "securepass123"
    })
    print("Invalid age (18):", response.status_code, response.json())

    # Invalid email
    response = client.post("/user", json={
        "username": "bob",
        "age": 30,
        "email": "not-an-email",
        "password": "securepass123"
    })
    print("Invalid email:", response.status_code, response.json())

    # Invalid password (too short)
    response = client.post("/user", json={
        "username": "alice",
        "age": 22,
        "email": "alice@example.com",
        "password": "short"
    })
    print("Invalid password (too short):", response.status_code, response.json())

    # Missing required field
    response = client.post("/user", json={
        "username": "charlie",
        "age": 28,
        "email": "charlie@example.com"
    })
    print("Missing password:", response.status_code, response.json())