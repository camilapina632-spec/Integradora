import conexionBD
from Security.seguridad import (
    cifrar_dato,
    descifrar_dato,
    encriptar_contrasena
)

from cryptography.fernet import InvalidToken


def esta_cifrado(dato):
    if not dato:
        return True
    try:    
        descifrar_dato(dato)
        return True
    except InvalidToken:
        if str(dato).startswith("gAAAA"):
            raise RuntimeError(
                "Hay datos cifrados con otra clave. Revisa clave.key."
            )
        return False


def es_hash_bcrypt(contrasena):
    if contrasena is None:
        return False

    return str(contrasena).startswith(
        ("$2a$", "$2b$", "$2y$")
    )


def migrar():
    conexion = conexionBD.asegurar_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        print("Iniciando migración de datos...")

        # Obtener bibliotecarios
        cursor.execute("""
            SELECT id, nombre, apellido_paterno,
                   apellido_materno, contraseña
            FROM bibliotecarios
        """)

        bibliotecarios = cursor.fetchall()

        # Obtener alumnos
        cursor.execute("""
            SELECT id, nombre, apellido_paterno,
                   apellido_materno
            FROM alumnos
        """)

        alumnos = cursor.fetchall()

        # Migrar bibliotecarios
        for fila in bibliotecarios:

            id_registro = fila["id"]

            nombre = fila["nombre"]
            paterno = fila["apellido_paterno"]
            materno = fila["apellido_materno"]

            if not esta_cifrado(nombre):
                nombre = cifrar_dato(nombre)

            if not esta_cifrado(paterno):
                paterno = cifrar_dato(paterno)

            if not esta_cifrado(materno):
                materno = cifrar_dato(materno)

            contrasena = fila["contraseña"]

            if not es_hash_bcrypt(contrasena):
                contrasena = encriptar_contrasena(
                    str(contrasena)
                )

            cursor.execute("""
                UPDATE bibliotecarios
                SET nombre = %s,
                    apellido_paterno = %s,
                    apellido_materno = %s,
                    contraseña = %s
                WHERE id = %s
            """, (
                nombre,
                paterno,
                materno,
                contrasena,
                id_registro
            ))

        # Migrar alumnos
        for fila in alumnos:

            id_registro = fila["id"]

            nombre = fila["nombre"]
            paterno = fila["apellido_paterno"]
            materno = fila["apellido_materno"]

            if not esta_cifrado(nombre):
                nombre = cifrar_dato(nombre)

            if not esta_cifrado(paterno):
                paterno = cifrar_dato(paterno)

            if not esta_cifrado(materno):
                materno = cifrar_dato(materno)

            cursor.execute("""
                UPDATE alumnos
                SET nombre = %s,
                    apellido_paterno = %s,
                    apellido_materno = %s
                WHERE id = %s
            """, (
                nombre,
                paterno,
                materno,
                id_registro
            ))

        conexion.commit()

        print("Migración completada correctamente.")
        print("Bibliotecarios:", len(bibliotecarios))
        print("Alumnos:", len(alumnos))

    except Exception as error:
        conexion.rollback()
        print("Error durante la migración:", error)

    finally:
        cursor.close()


if __name__ == "__main__":
    migrar()