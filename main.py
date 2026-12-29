import hashlib
import os
import secrets
from collections.abc import Generator
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from mysql.connector import MySQLConnection
from mysql.connector.errors import IntegrityError, Error as MySQLError
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="User CRUD API", redirect_slashes=False)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

HASH_ITERATIONS = 600_000


class UserFields(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    emailId: EmailStr

    @field_validator("firstname", "lastname")
    @classmethod
    def trim_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank.")
        return value


class UserCreate(UserFields):
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(UserFields):
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    firstname: str
    lastname: str
    emailId: EmailStr


def get_connection() -> Generator[MySQLConnection, None, None]:
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            database=os.getenv("DB_NAME", "python-task"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
        )
    except (MySQLError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not connect to MySQL. Check the database settings in .env.",
        ) from error

    try:
        yield connection
    finally:
        connection.close()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, HASH_ITERATIONS
    )
    return f"pbkdf2_sha256${HASH_ITERATIONS}${salt.hex()}${password_hash.hex()}"


def read_users(connection: MySQLConnection) -> list[dict[str, object]]:
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, firstname, lastname, emailId FROM users ORDER BY id"
        )
        return cursor.fetchall()
    finally:
        cursor.close()


@app.get("/", include_in_schema=False)
def home() -> Response:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/style.css", include_in_schema=False)
def stylesheet() -> Response:
    return FileResponse(BASE_DIR / "static" / "style.css", media_type="text/css")


@app.get("/app.js", include_in_schema=False)
def frontend_script() -> Response:
    return FileResponse(
        BASE_DIR / "static" / "app.js",
        media_type="application/javascript",
    )


@app.get("/api/users", response_model=list[UserResponse])
def list_users(
    connection: MySQLConnection = Depends(get_connection),
) -> list[dict[str, object]]:
    return read_users(connection)


@app.post(
    "/api/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    user: UserCreate, connection: MySQLConnection = Depends(get_connection)
) -> dict[str, object]:
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (firstname, lastname, emailId, password)
            VALUES (%s, %s, %s, %s)
            """,
            (
                user.firstname.strip(),
                user.lastname.strip(),
                str(user.emailId).lower(),
                hash_password(user.password),
            ),
        )
        connection.commit()
        user_id = cursor.lastrowid
    except IntegrityError as error:
        connection.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    finally:
        cursor.close()

    return {
        "id": user_id,
        "firstname": user.firstname.strip(),
        "lastname": user.lastname.strip(),
        "emailId": str(user.emailId).lower(),
    }


@app.patch("/api/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user: UserUpdate,
    connection: MySQLConnection = Depends(get_connection),
) -> dict[str, object]:
    cursor = connection.cursor()
    try:
        if user.password:
            cursor.execute(
                """
                UPDATE users
                SET firstname = %s, lastname = %s, emailId = %s, password = %s
                WHERE id = %s
                """,
                (
                    user.firstname.strip(),
                    user.lastname.strip(),
                    str(user.emailId).lower(),
                    hash_password(user.password),
                    user_id,
                ),
            )
        else:
            cursor.execute(
                """
                UPDATE users
                SET firstname = %s, lastname = %s, emailId = %s
                WHERE id = %s
                """,
                (
                    user.firstname.strip(),
                    user.lastname.strip(),
                    str(user.emailId).lower(),
                    user_id,
                ),
            )

        if cursor.rowcount == 0:
            cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
            if cursor.fetchone() is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found.",
                )
        connection.commit()
    except IntegrityError as error:
        connection.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email address already exists.",
        ) from error
    finally:
        cursor.close()

    return {
        "id": user_id,
        "firstname": user.firstname.strip(),
        "lastname": user.lastname.strip(),
        "emailId": str(user.emailId).lower(),
    }


@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int, connection: MySQLConnection = Depends(get_connection)
) -> Response:
    cursor = connection.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        connection.commit()
    finally:
        cursor.close()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
