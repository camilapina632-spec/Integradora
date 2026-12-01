# Modelo de Préstamos: guarda y consulta los préstamos en la base de datos
import conexionBD
from models.alumnos import Alumnos
from models.libros import Libros


class Prestamos:
    def __init__(self, alumno=0, libro=0, fecha_prestamo="", fecha_retorno=""):
        self._alumno = alumno
        self._libro = libro
        self._fecha_prestamo = fecha_prestamo
        self._fecha_retorno = fecha_retorno

    # Getters y setters de cada dato del préstamo
    @property
    def alumno(self):
        return self._alumno

    @alumno.setter
    def alumno(self, valor):
        self._alumno = valor

    @property
    def libro(self):
        return self._libro

    @libro.setter
    def libro(self, valor):
        self._libro = valor

    @property
    def fecha_prestamo(self):
        return self._fecha_prestamo

    @fecha_prestamo.setter
    def fecha_prestamo(self, valor):
        self._fecha_prestamo = valor

    @property
    def fecha_retorno(self):
        return self._fecha_retorno

    @fecha_retorno.setter
    def fecha_retorno(self, valor):
        self._fecha_retorno = valor

    def validar_alumno_y_libro(self):
        # Revisa que el alumno y el libro existan antes de guardar
        if not Alumnos.existe(self.alumno):
            raise ValueError(f"No existe ningún alumno con ID {self.alumno}.")
        if not Libros.existe(self.libro):
            raise ValueError(f"No existe ningún libro con ID {self.libro}.")

    def insertar(self):
        self.validar_alumno_y_libro()

        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """INSERT INTO `prestamos`
                     (`Alumno`, `Libro`, `fecha_prestamo`, `fecha_retorno`)
                     VALUES (%s, %s, %s, %s)"""
            datos = (self.alumno, self.libro, self.fecha_prestamo, self.fecha_retorno)
            cursor.execute(sql, datos)
            conexion.commit()
            return True
        except Exception:
            # Si algo falla, deshacemos los cambios y mandamos el error
            conexion.rollback()
            raise
        finally:
            cursor.close()

    @classmethod
    def consultar(cls, filtro=""):
        cursor = conexionBD.obtener_cursor(dictionary=True)
        try:
            # Traemos el préstamo junto con el nombre del libro y del alumno.
            # Si ya no existen, mostramos un texto en su lugar.
            sql = """SELECT `prestamos`.*,
                            COALESCE(CAST(`libros`.`titulo` AS CHAR), '(libro eliminado)') AS `libro_nombre`,
                            COALESCE(
                                CONCAT_WS(' ', `alumnos`.`nombre`, `alumnos`.`apellido_paterno`, `alumnos`.`apellido_materno`),
                                '(alumno eliminado)'
                            ) AS `alumno_nombre`
                     FROM `prestamos`
                     LEFT JOIN `libros` ON `libros`.`id` = `prestamos`.`Libro`
                     LEFT JOIN `alumnos` ON `alumnos`.`id` = `prestamos`.`Alumno`"""

            parametros = []
            if filtro:
                # Buscamos el texto en el título del libro y en el nombre del alumno
                sql += (
                    " WHERE CAST(`libros`.`titulo` AS CHAR) LIKE %s"
                    " OR `alumnos`.`nombre` LIKE %s"
                    " OR `alumnos`.`apellido_paterno` LIKE %s"
                    " OR `alumnos`.`apellido_materno` LIKE %s"
                )
                texto = f"%{filtro}%"
                parametros = [texto, texto, texto, texto]

            sql += " ORDER BY `prestamos`.`id`"
            cursor.execute(sql, parametros)
            return cursor.fetchall()
        finally:
            cursor.close()

    @classmethod
    def eliminar(cls, id_prestamo):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute("DELETE FROM `prestamos` WHERE `id` = %s", (id_prestamo,))
            conexion.commit()
            # True si se borró al menos un registro
            return cursor.rowcount > 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()

    def modificar(self, id_prestamo):
        self.validar_alumno_y_libro()

        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """UPDATE `prestamos` SET
                     `Alumno` = %s,
                     `Libro` = %s,
                     `fecha_prestamo` = %s,
                     `fecha_retorno` = %s
                     WHERE `id` = %s"""
            datos = (
                self.alumno,
                self.libro,
                self.fecha_prestamo,
                self.fecha_retorno,
                id_prestamo,
            )
            cursor.execute(sql, datos)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()