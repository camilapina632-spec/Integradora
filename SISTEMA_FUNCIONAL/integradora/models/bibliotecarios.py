# Modelo de Bibliotecarios: guarda y consulta los bibliotecarios en la base de datos
import conexionBD
from Security.seguridad import (
    cifrar_dato,
    descifrar_dato,
    encriptar_contrasena,
    verificar_contrasena
)

class Bibliotecarios:
    def __init__(
        self,
        nombre="",
        apellido_paterno="",
        apellido_materno="",
        turno="MATUTINO",
        contrasena=0,
    ):
        self._nombre = nombre
        self._apellido_paterno = apellido_paterno
        self._apellido_materno = apellido_materno
        self._turno = turno
        self._contrasena = contrasena

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        self._nombre = valor

    @property
    def apellido_paterno(self):
        return self._apellido_paterno

    @apellido_paterno.setter
    def apellido_paterno(self, valor):
        self._apellido_paterno = valor

    @property
    def apellido_materno(self):
        return self._apellido_materno

    @apellido_materno.setter
    def apellido_materno(self, valor):
        self._apellido_materno = valor

    @property
    def turno(self):
        return self._turno

    @turno.setter
    def turno(self, valor):
        self._turno = valor

    @property
    def contrasena(self):
        return self._contrasena

    @contrasena.setter
    def contrasena(self, valor):
        self._contrasena = valor

    @classmethod
    def existe(cls, id_bibliotecario):
        cursor = conexionBD.obtener_cursor()
        try:
            cursor.execute(
                "SELECT 1 FROM `bibliotecarios` WHERE `id` = %s LIMIT 1",
                (id_bibliotecario,),
            )
            return cursor.fetchone() is not None
        finally:
            cursor.close()

    @classmethod
    def asegurar_usuario_inicial(cls):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM `bibliotecarios`")
            cantidad = cursor.fetchone()[0]
            if cantidad == 0:
                sql = """INSERT INTO `bibliotecarios`
                         (`nombre`, `apellido_paterno`, `apellido_materno`, `turno`, `contraseña`)
                         VALUES (%s, %s, %s, %s, %s)"""
                datos = (cifrar_dato("Usuario1"),cifrar_dato("Admin"),"","MATUTINO",encriptar_contrasena("1234")
)
                cursor.execute(sql, datos)
                conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()


    @classmethod
    def verificar_acceso(cls, nombre, contrasena):
        cursor = conexionBD.obtener_cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM `bibliotecarios`"
            )

            filas = cursor.fetchall()

            for fila in filas:                
                nombre_original = descifrar_dato(fila["nombre"])
                if nombre_original == nombre:
                    if verificar_contrasena(
                        contrasena,
                        fila["contraseña"]
                    ):
                        fila["nombre"] = nombre_original
                        fila["apellido_paterno"] = descifrar_dato(
                            fila["apellido_paterno"]
                        )
                        fila["apellido_materno"] = descifrar_dato(
                            fila["apellido_materno"]
                        )

                        fila.pop("contraseña", None)

                        return fila

            return None

        finally:
            cursor.close()


    def insertar(self):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """INSERT INTO `bibliotecarios`
                     (`nombre`, `apellido_paterno`, `apellido_materno`, `turno`, `contraseña`)
                     VALUES (%s, %s, %s, %s, %s)"""
            datos = (
                cifrar_dato(self.nombre),
                cifrar_dato(self.apellido_paterno),
                cifrar_dato(self.apellido_materno),
                self.turno,
                encriptar_contrasena(str(self.contrasena)),
            )
            cursor.execute(sql, datos)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()

    @classmethod
    def consultar(cls, filtro=""):
        cursor = conexionBD.obtener_cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM `bibliotecarios` ORDER BY `id`"
            )

            registros = cursor.fetchall()

            for registro in registros:
                registro["nombre"] = descifrar_dato(registro["nombre"])
                registro["apellido_paterno"] = descifrar_dato(
                    registro["apellido_paterno"]
                )
                registro["apellido_materno"] = descifrar_dato(
                    registro["apellido_materno"]
                )

                # Nunca devolver el hash a la interfaz
                registro.pop("contraseña", None)

            if filtro:
                filtro = filtro.lower()

                registros = [
                    r for r in registros
                    if filtro in str(r["nombre"]).lower()
                    or filtro in str(r["apellido_paterno"]).lower()
                    or filtro in str(r["apellido_materno"]).lower()
                    or filtro in str(r["turno"]).lower()
                ]

            return registros

        finally:
            cursor.close()

    @classmethod
    def eliminar(cls, id_bibliotecario):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                "SELECT 1 FROM `prestamos` WHERE `id_bibliotecario` = %s LIMIT 1",
                (id_bibliotecario,),
            )
            if cursor.fetchone() is not None:
                raise ValueError(
                    "Hay préstamos asociados a los bibliotecarios seleccionados. "
                    "Elimina o actualiza esos préstamos primero."
                )

            cursor.execute(
                "DELETE FROM `bibliotecarios` WHERE `id` = %s", (id_bibliotecario,)
            )
            conexion.commit()
            return cursor.rowcount > 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()

    def modificar(self, id_bibliotecario):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        # Comprobar si la contraseña ya tiene un hash bcrypt
        hash_contrasena = str(self.contrasena)

        if not hash_contrasena.startswith("$2"):
            hash_contrasena = encriptar_contrasena(hash_contrasena)
        try:
            sql = """UPDATE `bibliotecarios` SET
                     `nombre` = %s,
                     `apellido_paterno` = %s,
                     `apellido_materno` = %s,
                     `turno` = %s,
                     `contraseña` = %s
                     WHERE `id` = %s"""
            datos = (
                cifrar_dato(self.nombre),
                cifrar_dato(self.apellido_paterno),
                cifrar_dato(self.apellido_materno),
                self.turno,
                hash_contrasena,
                id_bibliotecario,
            )
            cursor.execute(sql, datos)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()