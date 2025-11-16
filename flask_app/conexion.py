import mysql.connector
from mysql.connector import Error

def obtener_conexion():
    """
    Crea y devuelve una conexión activa a la base de datos MySQL.
    Si algo falla, muestra el error en consola y devuelve None.
    """
    try:
        conexion = mysql.connector.connect(
            host="127.0.0.1",      # 🔹 IP del servidor Ubuntu (donde corre XAMPP)
            user="root",          # 🔹 Usuario creado para Flask en MySQL
            password="",          # 🔹 Contraseña del usuario
            database="paqueteria",   # 🔹 Nombre de tu base de datos
            port=3306                  # 🔹 Puerto por defecto de MySQL
        )

        if conexion.is_connected():
            
            print("conexion exitosa")
            return conexion

    except Error as e:
        print("❌ Error al conectar con MySQL:", e)
        return None
