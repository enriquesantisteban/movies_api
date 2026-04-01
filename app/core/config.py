from datetime import timedelta

JWT_SECRET_KEY = "clave-secreta-super-segura-para-tu-api"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

DB_CONFIG = {
    "host": "localhost",   # 👈 antes mysql
    "user": "root",
    "password": "",
    "database": "movies_api",
    "port": 3306
}