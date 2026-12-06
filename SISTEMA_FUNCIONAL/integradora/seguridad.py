from cryptography.fernet import Fernet
import bcrypt
from pathlib import Path

# Ruta donde se almacenará la clave de cifrado
RUTA_CLAVE = Path(__file__).parent / "clave.key"


# Crear la clave solamente la primera vez
if not RUTA_CLAVE.exists():
    clave = Fernet.generate_key()
    RUTA_CLAVE.write_bytes(clave)

# Cargar la clave existente
CLAVE = RUTA_CLAVE.read_bytes()

# Crear el objeto de cifrado
cifrador = Fernet(CLAVE)


# CIFRADO DE INFORMACIÓN PERSONAL
def cifrar_dato(dato):
    if dato is None or dato == "":
        return dato

    return cifrador.encrypt(
        str(dato).encode("utf-8")
    ).decode("utf-8")


# DESCIFRADO DE INFORMACIÓN PERSONAL
def descifrar_dato(dato):
    if dato is None or dato == "":
        return dato

    return cifrador.decrypt(
        dato.encode("utf-8")
    ).decode("utf-8")


# GENERAR HASH DE CONTRASEÑA
def encriptar_contrasena(contrasena):
    return bcrypt.hashpw(
        contrasena.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


# VERIFICAR CONTRASEÑA
def verificar_contrasena(contrasena, hash_guardado):
    return bcrypt.checkpw(
        contrasena.encode("utf-8"),
        hash_guardado.encode("utf-8")
    )
