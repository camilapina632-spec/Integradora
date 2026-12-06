import conexionBD
from Security.seguridad import cifrar_dato, descifrar_dato

class Alumnos:
    def __init__(
        self,
        nombre="",
        apellido_paterno="",
        apellido_materno="",
        grado=0,
        grupo="",
        turno="MATUTINO",
    ):
        self._nombre = nombre
        self._apellido_paterno = apellido_paterno
        self._apellido_materno = apellido_materno
        self._grado = grado
        self._grupo = grupo
        self._turno = turno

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
    def grado(self):
        return self._grado

    @grado.setter
    def grado(self, valor):
        self._grado = valor

    @property
    def grupo(self):
        return self._grupo

    @grupo.setter
    def grupo(self, valor):
        self._grupo = valor

    @property
    def turno(self):
        return self._turno

    @turno.setter
    def turno(self, valor):
        self._turno = valor

    @classmethod
    def existe(cls, id_alumno):
        cursor = conexionBD.obtener_cursor()
        try:
            cursor.execute("SELECT 1 FROM `alumnos` WHERE `id` = %s LIMIT 1", (id_alumno,))
            return cursor.fetchone() is not None
        finally:
            cursor.close()

    def insertar(self):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """INSERT INTO `alumnos`
                     (`nombre`, `apellido_paterno`, `apellido_materno`, `grado`, `grupo`, `turno`)
                     VALUES (%s, %s, %s, %s, %s, %s)"""
            datos = (
                cifrar_dato(self.nombre),
                cifrar_dato(self.apellido_paterno),
                cifrar_dato(self.apellido_materno),
                self.grado,
                self.grupo,
                self.turno,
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
            sql = "SELECT * FROM `alumnos` ORDER BY `id`"
            cursor.execute(sql)
            registros = cursor.fetchall()

            # Recuperar los datos originales
            for registro in registros:
                registro["nombre"] = descifrar_dato(registro["nombre"])
                registro["apellido_paterno"] = descifrar_dato(
                    registro["apellido_paterno"]
                )
                registro["apellido_materno"] = descifrar_dato(
                    registro["apellido_materno"]
                )

            # Buscar después de descifrar
            if filtro:
                filtro = filtro.lower()

                registros = [
                    r for r in registros
                    if filtro in str(r["nombre"]).lower()
                    or filtro in str(r["apellido_paterno"]).lower()
                    or filtro in str(r["apellido_materno"]).lower()
                    or filtro in str(r["grupo"]).lower()
                    or filtro in str(r["turno"]).lower()
                ]

            return registros

        finally:
            cursor.close()

    @classmethod
    def eliminar(cls, id_alumno):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM `prestamos` WHERE `alumno` = %s", (id_alumno,))
            cantidad_prestamos = cursor.fetchone()[0]
            if cantidad_prestamos > 0:
                raise ValueError(
                    "Hay préstamos asociados a los alumnos seleccionados. "
                    "Elimina o actualiza esos préstamos primero."
                )

            cursor.execute("DELETE FROM `alumnos` WHERE `id` = %s", (id_alumno,))
            conexion.commit()
            return cursor.rowcount > 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()

    def modificar(self, id_alumno):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """UPDATE `alumnos` SET
                     `nombre` = %s,
                     `apellido_paterno` = %s,
                     `apellido_materno` = %s,
                     `grado` = %s,
                     `grupo` = %s,
                     `turno` = %s
                     WHERE `id` = %s"""
            datos = (
                cifrar_dato(self.nombre),
                cifrar_dato(self.apellido_paterno),
                cifrar_dato(self.apellido_materno),
                self.grado,
                self.grupo,
                self.turno,
                id_alumno,
            )
            cursor.execute(sql, datos)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()