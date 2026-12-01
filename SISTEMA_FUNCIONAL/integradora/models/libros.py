# Modelo de Libros: guarda y consulta los libros en la base de datos
import conexionBD


class Libros:
    def __init__(self, titulo="", autor="", anio_publicacion=2000, isbn=0):
        self._titulo = titulo
        self._autor = autor
        self._anio_publicacion = anio_publicacion
        self._isbn = isbn

    # Getters y setters de cada dato del libro
    @property
    def titulo(self):
        return self._titulo

    @titulo.setter
    def titulo(self, valor):
        self._titulo = valor

    @property
    def autor(self):
        return self._autor

    @autor.setter
    def autor(self, valor):
        self._autor = valor

    @property
    def anio_publicacion(self):
        return self._anio_publicacion

    @anio_publicacion.setter
    def anio_publicacion(self, valor):
        self._anio_publicacion = valor

    @property
    def isbn(self):
        return self._isbn

    @isbn.setter
    def isbn(self, valor):
        self._isbn = valor

    @classmethod
    def existe(cls, id_libro):
        # Devuelve True si hay un libro con ese id
        cursor = conexionBD.obtener_cursor()
        try:
            cursor.execute("SELECT 1 FROM `libros` WHERE `id` = %s LIMIT 1", (id_libro,))
            return cursor.fetchone() is not None
        finally:
            cursor.close()

    def insertar(self):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """INSERT INTO `libros`
                     (`titulo`, `autor`, `anio_publicacion`, `ISBN`)
                     VALUES (%s, %s, %s, %s)"""
            datos = (self.titulo, self.autor, self.anio_publicacion, self.isbn)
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
            sql = "SELECT * FROM `libros`"
            parametros = []

            if filtro:
                # Buscamos el texto en título, autor, ISBN y año
                sql += (
                    " WHERE CAST(`titulo` AS CHAR) LIKE %s OR `autor` LIKE %s"
                    " OR CAST(`ISBN` AS CHAR) LIKE %s OR CAST(`anio_publicacion` AS CHAR) LIKE %s"
                )
                texto = f"%{filtro}%"
                parametros = [texto, texto, texto, texto]

            sql += " ORDER BY `id`"
            cursor.execute(sql, parametros)
            return cursor.fetchall()
        finally:
            cursor.close()

    @classmethod
    def eliminar(cls, id_libro):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            # No se puede borrar un libro si tiene préstamos
            cursor.execute("SELECT COUNT(*) FROM `prestamos` WHERE `Libro` = %s", (id_libro,))
            cantidad_prestamos = cursor.fetchone()[0]
            if cantidad_prestamos > 0:
                raise ValueError(
                    "Hay préstamos asociados a los libros seleccionados. "
                    "Elimina o actualiza esos préstamos primero."
                )

            cursor.execute("DELETE FROM `libros` WHERE `id` = %s", (id_libro,))
            conexion.commit()
            # True si se borró al menos un registro
            return cursor.rowcount > 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()

    def modificar(self, id_libro):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """UPDATE `libros` SET
                     `titulo` = %s,
                     `autor` = %s,
                     `anio_publicacion` = %s,
                     `ISBN` = %s
                     WHERE `id` = %s"""
            datos = (self.titulo, self.autor, self.anio_publicacion, self.isbn, id_libro)
            cursor.execute(sql, datos)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()