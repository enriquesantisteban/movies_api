import mysql.connector
from app.core.config import DB_CONFIG

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    print("Conexión a MySQL exitosa ✅")
    conn.close()
except Exception as e:
    print("Error al conectar con MySQL:", e)