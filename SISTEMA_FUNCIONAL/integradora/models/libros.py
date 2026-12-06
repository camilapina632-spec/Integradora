import conexionBD


class Libros:
    def __init__(self, titulo="", autor="", anio_publicacion=2000, isbn=0):
        self._titulo = titulo
        self._autor = autor
        self._anio_publicacion = anio_publicacion
        self._isbn = isbn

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
    def existe(cls, isbn):
        cursor = conexionBD.obtener_cursor()
        try:
            cursor.execute("SELECT 1 FROM `libros` WHERE `ISBN` = %s LIMIT 1", (isbn,))
            return cursor.fetchone() is not None
        finally:
            cursor.close()

    def insertar(self):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """INSERT INTO `libros`
                     (`ISBN`, `titulo`, `autor`, `anio_publicacion`)
                     VALUES (%s, %s, %s, %s)"""
            datos = (self.isbn, self.titulo, self.autor, self.anio_publicacion)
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
            sql = """
                SELECT
                    `ISBN` AS `ISBN`,
                    `titulo`,
                    `autor`,
                    `anio_publicacion`
                FROM `libros`
            """
            parametros = []

            if filtro:
                sql += (
                    " WHERE `titulo` LIKE %s OR `autor` LIKE %s"
                    " OR `ISBN` LIKE %s OR `anio_publicacion` LIKE %s"
                )
                texto = f"%{filtro}%"
                parametros = [texto, texto, texto, texto]

            sql += " ORDER BY `ISBN`"
            cursor.execute(sql, parametros)
            resultado = cursor.fetchall()
            print(resultado)
            return resultado
        finally:
            cursor.close()

    @classmethod
    def eliminar(cls, isbn):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            cursor.execute("SELECT 1 FROM `prestamos` WHERE `libro` = %s LIMIT 1", (isbn,))
            if cursor.fetchone() is not None:
                raise ValueError(
                    "Hay préstamos asociados a los libros seleccionados. "
                    "Elimina o actualiza esos préstamos primero."
                )

            cursor.execute("DELETE FROM `libros` WHERE `ISBN` = %s", (isbn,))
            conexion.commit()
            return cursor.rowcount > 0
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()

    def modificar(self, isbn_original):
        conexion = conexionBD.asegurar_conexion()
        cursor = conexion.cursor()
        try:
            sql = """UPDATE `libros` SET
                     `ISBN` = %s,
                     `titulo` = %s,
                     `autor` = %s,
                     `anio_publicacion` = %s
                     WHERE `ISBN` = %s"""
            datos = (
                self.isbn,
                self.titulo,
                self.autor,
                self.anio_publicacion,
                isbn_original,
            )
            cursor.execute(sql, datos)
            conexion.commit()
            return True
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()