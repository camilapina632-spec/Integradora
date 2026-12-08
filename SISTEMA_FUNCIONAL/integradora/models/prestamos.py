import conexionBD
from models.alumnos import Alumnos
from models.libros import Libros
from models.bibliotecarios import Bibliotecarios
from Security.seguridad import descifrar_dato



class Prestamos:
    def __init__(self,alumno=0,libro=0,fecha_prestamo="",fecha_retorno="",id_bibliotecario=0, usuario_activo=None):
        self._alumno = alumno
        self._libro = libro
        self._fecha_prestamo = fecha_prestamo
        self._fecha_retorno = fecha_retorno
        self._id_bibliotecario = usuario_activo["id"] if usuario_activo else id_bibliotecario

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

    @property
    def id_bibliotecario(self):
        return self._id_bibliotecario

    @id_bibliotecario.setter
    def id_bibliotecario(self, valor):
        self._id_bibliotecario = valor

    def validar_relaciones(self, id_prestamo=None):
        if not Alumnos.existe(self.alumno):
            raise ValueError(f"No existe ningún alumno con ID {self.alumno}.")
        if not Libros.existe(self.libro):
            raise ValueError(f"No existe ningún libro con ISBN {self.libro}.")
        if not Bibliotecarios.existe(self.id_bibliotecario):
            raise ValueError(
                f"No existe ningún bibliotecario con ID {self.id_bibliotecario}."
            )
        if self.libro_prestado_activo(self.libro, excluir_id_prestamo=id_prestamo):
            raise ValueError(
                f"El libro con ISBN {self.libro} ya cuenta con un préstamo activo."
            )


    def insertar(self):
        self.validar_relaciones()
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """INSERT INTO `prestamos`
                     (`alumno`, `libro`, `fecha_prestamo`, `fecha_retorno`,
                      `id_bibliotecario`)
                     VALUES (%s, %s, %s, %s, %s)"""
            datos = (self.alumno, self.libro, self.fecha_prestamo, self.fecha_retorno, self.id_bibliotecario)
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
            sql = """SELECT `prestamos`.*,
                            `prestamos`.`id` AS `id`,                
                            `libros`.`titulo` AS `titulo_libro`,
                            `alumnos`.`nombre`,
                            `alumnos`.`apellido_paterno`,
                            `alumnos`.`apellido_materno`,
                            `bibliotecarios`.`nombre` AS `bib_nombre`,
                            `bibliotecarios`.`apellido_paterno` AS `bib_ap_pat`,
                            `bibliotecarios`.`apellido_materno` AS `bib_ap_mat`
                     FROM `prestamos`
                     LEFT JOIN `libros`
                            ON `libros`.`ISBN` = `prestamos`.`libro`
                     LEFT JOIN `alumnos`
                            ON `alumnos`.`id` = `prestamos`.`alumno`
                     LEFT JOIN `bibliotecarios`
                            ON `bibliotecarios`.`id` = `prestamos`.`id_bibliotecario`
                     ORDER BY `prestamos`.`id`"""
            cursor.execute(sql)
            filas = cursor.fetchall()

            def descifrar(valor):
                # Con LEFT JOIN, si el alumno o bibliotecario se eliminó, llega None
                if valor:
                    return descifrar_dato(valor)
                return ""

            for fila in filas:
                titulo = fila.pop("titulo_libro", None)
                if isinstance(titulo, bytes):
                    titulo = titulo.decode("utf-8", errors="replace")
                fila["libro_nombre"] = titulo if titulo else "(libro eliminado)"

                fila["nombre"] = descifrar(fila["nombre"])
                fila["apellido_paterno"] = descifrar(fila["apellido_paterno"])
                fila["apellido_materno"] = descifrar(fila["apellido_materno"])
                fila["bib_nombre"] = descifrar(fila["bib_nombre"])
                fila["bib_ap_pat"] = descifrar(fila["bib_ap_pat"])
                fila["bib_ap_mat"] = descifrar(fila["bib_ap_mat"])

                partes_alumno = [
                    p for p in (fila["nombre"], fila["apellido_paterno"], fila["apellido_materno"]) if p
                ]
                fila["alumno_nombre"] = (
                    " ".join(partes_alumno) if partes_alumno else "(alumno eliminado)"
                )

                partes_bib = [
                    p for p in (fila["bib_nombre"], fila["bib_ap_pat"], fila["bib_ap_mat"]) if p
                ]
                fila["bibliotecario_nombre"] = (
                    " ".join(partes_bib) if partes_bib else "(bibliotecario eliminado)"
                )

            # Buscar después de descifrar (libro, alumno o bibliotecario)
            if filtro:
                filtro = filtro.lower()
                filas = [
                    f for f in filas
                    if filtro in str(f["libro_nombre"]).lower()
                    or filtro in f["alumno_nombre"].lower()
                    or filtro in f["bibliotecario_nombre"].lower()
                ]

            return filas
        finally:
            cursor.close()
    @classmethod
    def eliminar(cls, id_prestamo):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute("DELETE FROM `prestamos` WHERE `id` = %s", (id_prestamo,))
            conexion.commit()
            return cursor.rowcount > 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()

    @classmethod
    def cambiar_estado(cls, id_prestamo, activo):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute(
                "UPDATE `prestamos` SET `activo` = %s WHERE `id` = %s",
                (1 if activo else 0, id_prestamo),
            )
            conexion.commit()
            return cursor.rowcount > 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()
            
    def modificar(self, id_prestamo):
        self.validar_relaciones()

        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """UPDATE `prestamos` SET
                     `alumno` = %s,
                     `libro` = %s,
                     `fecha_prestamo` = %s,
                     `fecha_retorno` = %s,
                     `id_bibliotecario` = %s
                     WHERE `id` = %s"""
            datos = (
                self.alumno,
                self.libro,
                self.fecha_prestamo,
                self.fecha_retorno,
                self.id_bibliotecario,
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

    @classmethod
    def libro_prestado_activo(cls, isbn, excluir_id_prestamo=None):
        cursor = conexionBD.obtener_cursor()
        try:
            if excluir_id_prestamo is not None:
                cursor.execute(
                    """SELECT 1 FROM `prestamos`
                       WHERE `libro` = %s AND `activo` = 1 AND `id` != %s
                       LIMIT 1""",
                    (isbn, excluir_id_prestamo),
                )
            else:
                cursor.execute(
                    """SELECT 1 FROM `prestamos`
                       WHERE `libro` = %s AND `activo` = 1
                       LIMIT 1""",
                    (isbn,),
                )
            return cursor.fetchone() is not None
        finally:
            cursor.close()
