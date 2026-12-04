import mysql.connector
from mysql.connector import Error as MySQLError

CONFIG_BD = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "database": "bd_control_libro",
}

conexion = None
cursor = None


def asegurar_conexion():
    global conexion, cursor
    if conexion is None or not conexion.is_connected():
        conexion = mysql.connector.connect(**CONFIG_BD)
        conexion.autocommit = False
        cursor = conexion.cursor(buffered=True)
    return conexion


def obtener_cursor(dictionary=False):
    con = asegurar_conexion()
    return con.cursor(dictionary=dictionary, buffered=True)


def cerrar_conexion():
    global conexion, cursor
    try:
        if cursor is not None:
            cursor.close()
    except Exception:
        pass
    try:
        if conexion is not None and conexion.is_connected():
            conexion.close()
    except Exception:
        pass
    cursor = None
    conexion = None


try:
    asegurar_conexion()
except MySQLError:
    print("...¡Por el momento no es posible conectarse con la base de datos intentelo mas tarde!...")
