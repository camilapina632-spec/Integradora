from datetime import datetime
from mysql.connector import Error as MySQLError

import conexionBD
from models.alumnos import Alumnos
from models.bibliotecarios import Bibliotecarios
from models.libros import Libros
from models.prestamos import Prestamos

FORMATO_FECHA = "%d/%m/%Y"


def _nombre_completo(registro):
    nombre = str(registro.get("nombre", "")).strip()
    paterno = str(registro.get("apellido_paterno", "")).strip()
    materno = str(registro.get("apellido_materno", "")).strip()

    completo = nombre + " " + paterno + " " + materno
    return completo.strip()


def _construir_libro(d):
    return Libros(d["titulo"], d["autor"], d["anio_publicacion"], d["ISBN"])


def _construir_bibliotecario(d):
    return Bibliotecarios(
        d["nombre"], d["apellido_paterno"], d["apellido_materno"], d["turno"], d["contraseña"]
    )


def _construir_alumno(d):
    return Alumnos(
        d["nombre"], d["apellido_paterno"], d["apellido_materno"], d["grado"], d["grupo"], d["turno"]
    )


def _construir_prestamo(d):
    return Prestamos(
        d["alumno"],
        d["libro"],
        d["fecha_prestamo"],
        d["fecha_retorno"],
        d["id_bibliotecario"],
    )


def _fila_libro(r):
    titulo = str(r["titulo"])
    detalle = f"ISBN {r['ISBN']} · {r['autor']} · {r['anio_publicacion']}"
    return titulo, detalle


def _fila_bibliotecario(r):
    titulo = _nombre_completo(r)
    detalle = f"ID {r['id']} · Turno {r['turno']}"
    return titulo, detalle


def _fila_alumno(r):
    titulo = _nombre_completo(r)
    detalle = f"ID {r['id']} · Grado {r['grado']} · Grupo {r['grupo']} · {r['turno']}"
    return titulo, detalle


def _fila_prestamo(r):
    titulo = f"Alumno {r['alumno']} ({r['alumno_nombre']}) · Libro {r['libro']} ({r['libro_nombre']})"
    detalle = (
        f"ID {r['id']} · Préstamo: {str(r['fecha_prestamo'])[:10]}"
        f" · Devolución: {str(r['fecha_retorno'])[:10]}"
        f" · Bibliotecario: {r['bibliotecario_nombre']}"
    )
    return titulo, detalle


MODULOS = {
    "libros": {
        "tabla": "libros",
        "llave": "ISBN",
        "modelo": Libros,
        "etiqueta": "Libros",
        "plural": "Libros",
        "buscador": "BUSCAR POR NOMBRE",
        "campos": [
            ("ISBN", "ISBN", "Nuevo ISBN", "isbn"),
            ("titulo", "Título", "Nuevo Título", "texto_o_num"),
            ("autor", "Autor", "Nuevo Autor", "texto"),
            ("anio_publicacion", "Año de publicación", "Nuevo año de publicación", "anio"),
        ],
        "construir": _construir_libro,
        "fila": _fila_libro,
    },
    "bibliotecarios": {
        "tabla": "bibliotecarios",
        "llave": "id",
        "modelo": Bibliotecarios,
        "etiqueta": "Bibliotecarios",
        "plural": "Bibliotecarios",
        "buscador": "BUSCAR POR NOMBRE",
        "campos": [
            ("nombre*", "Nombre(s)*", "Nuevo Nombre(s)*", "texto"),
            ("apellido_paterno*", "Apellido paterno*", "Nuevo Apellido Paterno*", "texto"),
            ("apellido_materno*", "Apellido materno*", "Nuevo Apellido Materno*", "texto"),
            ("turno*", "Turno*", "Nuevo Turno*", "turno"),
            ("contraseña*", "Contraseña*", "Nueva Contraseña*", "clave_num"),
        ],
        "construir": _construir_bibliotecario,
        "fila": _fila_bibliotecario,
    },
    "alumnos": {
        "tabla": "alumnos",
        "llave": "id",
        "modelo": Alumnos,
        "etiqueta": "Alumnos",
        "plural": "Alumnos",
        "buscador": "BUSCAR POR NOMBRE",
        "campos": [
            ("nombre*", "Nombre(s)*", "Nuevo Nombre(s)*", "texto"),
            ("apellido_paterno*", "Apellido paterno*", "Nuevo Apellido Paterno*", "texto"),
            ("apellido_materno*", "Apellido materno*", "Nuevo Apellido Materno*", "texto"),
            ("grado", "Grado", "Nuevo Grado", "entero"),
            ("grupo", "Grupo", "Nuevo Grupo", "texto"),
            ("turno*", "Turno*", "Nuevo Turno*", "turno"),
        ],
        "construir": _construir_alumno,
        "fila": _fila_alumno,
    },
    "prestamos": {
        "tabla": "prestamos",
        "llave": "id",
        "modelo": Prestamos,
        "etiqueta": "Préstamos",
        "plural": "Préstamos",
        "buscador": "BUSCAR POR LIBRO, ALUMNO O BIBLIOTECARIO",
        "campos": [
            ("libro*", "ISBN del libro", "Nuevo ISBN del libro", "id:libros"),
            ("alumno*", "ID del alumno", "Nuevo ID del alumno", "id:alumnos"),
            ("fecha_prestamo*", "Fecha de préstamo", "Nueva fecha de préstamo", "fecha_hora"),
            ("fecha_retorno*", "Fecha de devolución", "Nueva fecha de devolución", "fecha_solo"),
        ],
        "construir": _construir_prestamo,
        "fila": _fila_prestamo,
    },
}


class ControlLibroController:
    def __init__(self, vista):
        self.vista = vista
        self.usuario_activo = None
        self.modulos = MODULOS

    def iniciar(self):
        try:
            conexionBD.asegurar_conexion()
            Bibliotecarios.asegurar_usuario_inicial()
            self.vista.mostrar_login()
        except MySQLError as err:
            self.vista.mostrar_login()
            self.vista.ventana.after(100, lambda: self.vista.mostrar_alerta(
                False,
                mensaje="No se pudo conectar a la base de datos",
                detalle=f"Revisa la conexión con 'bd_controllibro' en MySQL. Detalle: {err}",
            ))

    def iniciar_sesion(self, usuario, contrasena):
        usuario = usuario.strip()
        contrasena = contrasena.strip()

        if usuario == "" or contrasena == "":
            self.vista.mostrar_alerta(False, detalle="Escribe tu usuario y tu contraseña.")
            return

        try:
            fila = Bibliotecarios.verificar_acceso(usuario, contrasena)
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error al consultar 'bibliotecarios': {err}")
            return

        if fila is None:
            self.vista.mostrar_alerta(False, detalle="Usuario o contraseña incorrectos.")
            return

        self.usuario_activo = dict(fila)
        self.vista.mostrar_principal()

    def cerrar_sesion(self):
        self.usuario_activo = None
        self.vista.mostrar_login()

    def ir_inicio(self):
        if self.usuario_activo:
            self.vista.mostrar_principal()

    def obtener_registros(self, clave, filtro=""):
        cfg = self.modulos[clave]
        try:
            return cfg["modelo"].consultar(filtro.strip())
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error al cargar registros: {err}")
            return []

    def guardar_registro(self, clave, valores, registro=None):
        cfg = self.modulos[clave]

        editar = registro is not None

        try:
            datos_validados = self._validar_formulario(cfg, valores, registro)

            if editar and not datos_validados:
                raise ValueError("No hay cambios para guardar.")

            if editar:
                completo = dict(registro)
            else:
                completo = {}
            completo.update(datos_validados)

            if clave == "prestamos" and not editar:
                if not self.usuario_activo:
                    raise ValueError("Inicia sesión para registrar préstamos.")
                completo["id_bibliotecario"] = self.usuario_activo["id"]

            objeto = cfg["construir"](completo)

            if editar:
                ok = objeto.modificar(registro[cfg["llave"]])
            else:
                ok = objeto.insertar()

            if not ok:
                raise ValueError("No se pudo guardar el registro en la base de datos.")

        except ValueError as err:
            self.vista.mostrar_alerta(False, detalle=str(err))
            return
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error de MySQL: {err}")
            return

        self.vista.mostrar_alerta(True, al_cerrar=lambda: self.vista.mostrar_lista(clave))

    def eliminar_registros(self, clave, ids):
        cfg = self.modulos[clave]

        if not ids:
            self.vista.mostrar_alerta(False, detalle="Selecciona al menos un registro para eliminar.")
            return

        if clave == "bibliotecarios" and self.usuario_activo:
            if self.usuario_activo["id"] in ids:
                self.vista.mostrar_alerta(
                    False, detalle="No puedes eliminar al bibliotecario con la sesión activa."
                )
                return

        try:
            for llave in ids:
                cfg["modelo"].eliminar(llave)
        except ValueError as err:
            self.vista.mostrar_alerta(False, detalle=str(err))
            return
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error de MySQL: {err}")
            return

        self.vista.mostrar_alerta(True, al_cerrar=lambda: self.vista.mostrar_lista(clave))

    def _validar_formulario(self, cfg, valores, registro):
        datos = {}

        for col, etiqueta, _, tipo in cfg["campos"]:
            texto = valores[col].strip()

            if texto == "":
                if registro is not None:
                    continue
                raise ValueError(f"El campo «{etiqueta}» es obligatorio.")

            if tipo == "texto":
                if len(texto) > 120:
                    raise ValueError(f"«{etiqueta}» no puede exceder 120 caracteres.")
                valor = texto

            elif tipo == "texto_o_num":
                if len(texto) > 100:
                    raise ValueError(f"«{etiqueta}» no puede exceder 100 caracteres.")
                if texto.isdigit():
                    valor = int(texto)
                else:
                    valor = texto

            elif tipo == "isbn":
                if not texto.isdigit() or int(texto) <= 0:
                    raise ValueError(f"«{etiqueta}» debe ser un número entero positivo.")
                if len(texto) > 13:
                    raise ValueError(f"«{etiqueta}» no puede exceder 13 dígitos.")
                valor = int(texto)

                existente = registro is not None and registro.get("ISBN") == valor
                if not existente and Libros.existe(valor):
                    raise ValueError(f"Ya existe un libro con {etiqueta} {valor}.")

            elif tipo == "entero" or tipo.startswith("id:"):
                if not texto.isdigit() or int(texto) <= 0:
                    raise ValueError(f"«{etiqueta}» debe ser un número entero positivo.")
                valor = int(texto)

                if tipo == "id:libros" and not Libros.existe(valor):
                    raise ValueError(f"No existe ningún libro con ISBN {valor}.")
                if tipo == "id:alumnos" and not Alumnos.existe(valor):
                    raise ValueError(f"No existe ningún alumno con ID {valor}.")

            elif tipo == "anio":
                if not texto.isdigit() or len(texto) != 4:
                    raise ValueError(f"«{etiqueta}» debe ser un año válido de 4 dígitos (AAAA).")
                valor = int(texto)

            elif tipo == "turno":
                turno = texto.upper()
                if turno != "MATUTINO" and turno != "VESPERTINO":
                    raise ValueError("«Turno» debe ser MATUTINO o VESPERTINO.")
                valor = turno

            elif tipo == "clave_num":
                if not texto.isdigit():
                    raise ValueError("«Contraseña» debe contener solo dígitos numéricos.")
                valor = int(texto)

            elif tipo == "fecha_hora" or tipo == "fecha_solo":
                try:
                    fecha = datetime.strptime(texto, FORMATO_FECHA)
                except ValueError:
                    raise ValueError(f"«{etiqueta}» debe tener el formato DD/MM/AAAA.")

                if tipo == "fecha_hora":
                    valor = fecha.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    valor = fecha.strftime("%Y-%m-%d")

            else:
                valor = texto

            datos[col] = valor

        if cfg["tabla"] == "prestamos":
            if registro is not None:
                base = dict(registro)
            else:
                base = {}
            base.update(datos)

            if "fecha_prestamo" in base and "fecha_retorno" in base:
                fecha_prestamo = datetime.strptime(str(base["fecha_prestamo"])[:10], "%Y-%m-%d")
                fecha_retorno = datetime.strptime(str(base["fecha_retorno"])[:10], "%Y-%m-%d")
                if fecha_retorno < fecha_prestamo:
                    raise ValueError("La fecha de devolución no puede ser anterior a la fecha de préstamo.")

        return datos

    @staticmethod
    def cerrar_aplicacion(ventana):
        conexionBD.cerrar_conexion()
        ventana.destroy()