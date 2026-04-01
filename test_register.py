from app.db.mysql import get_db_connection
from app.models.user import UserCreate
from app.services.users_service import register_user

# Crear un usuario de prueba
test_user = UserCreate(username="enrique_test", password="123456")

# Conectar a MySQL
db_gen = get_db_connection()
db = next(db_gen)  # obtener conexión del generador

try:
    register_user(test_user, db)
    print("Usuario registrado ✅")
except Exception as e:
    print("Error al registrar usuario:", e)
finally:
    db.close()