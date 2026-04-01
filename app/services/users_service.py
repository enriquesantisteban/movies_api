import mysql.connector
from fastapi import HTTPException, status
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token
)
from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta

def register_user(user, db):
    cursor = db.cursor()
    try:
        password_hash = get_password_hash(user.password[:72])  # Limitar a 72 caracteres para bcrypt
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (user.username, get_password_hash(user.password))
        )
        db.commit()
    except mysql.connector.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El nombre de usuario ya existe"
        )
    finally:
        cursor.close()


def authenticate_user(username: str, password: str, db):
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, password FROM users WHERE username = %s",
        (username,)
    )
    user = cursor.fetchone()
    cursor.close()

    if not user or not verify_password(password, user["password"]):
        return None

    return user


def login_user(form_data, db):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token(
        data={"sub": user["id"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }