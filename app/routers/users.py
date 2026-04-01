from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from app.models.user import UserCreate, Token
from app.db.mysql import get_db_connection
from app.services.users_service import register_user, login_user

router = APIRouter(tags=["Users"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserCreate, db=Depends(get_db_connection)):
    register_user(user, db)
    return {"message": "Usuario registrado exitosamente"}

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(),
          db=Depends(get_db_connection)):
    return login_user(form_data, db)