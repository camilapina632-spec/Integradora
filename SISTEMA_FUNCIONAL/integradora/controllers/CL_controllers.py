"""Controlador principal de ControlLibro."""
from datetime import datetime
import re
from mysql.connector import Error as MySQLError

import conexionBD
from models.alumnos import Alumnos
from models.bibliotecarios import Bibliotecarios
from models.libros import Libros
from models.prestamos import Prestamos

# Así se escriben las fechas en el formulario
FORMATO_FECHA = "%d/%m/%Y"


# ---------- Funciones de ayuda ----------
def _nombre_completo(registro):
    # Junta el nombre con los apellidos
    nombre = str(registro.get("nombre", "")).strip()
    paterno = str(registro.get("apellido_paterno", "")).strip()
    materno = str(registro.get("apellido_materno", "")).strip()

    completo = nombre + " " + paterno + " " + materno
    return completo.strip()


# Estas funciones crean el objeto de cada modelo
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
    return Prestamos(d["Alumno"], d["Libro"], d["fecha_prestamo"], d["fecha_retorno"])


# Estas funciones arman el texto que se ve en la lista
def _fila_libro(r):
    titulo = str(r["titulo"])
    detalle = f"ID {r['id']} · {r['autor']} · ISBN {r['ISBN']} · {r['anio_publicacion']}"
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
    titulo = f"Alumno {r['Alumno']} ({r['alumno_nombre']}) · Libro {r['Libro']} ({r['libro_nombre']})"
    detalle = (
        f"ID {r['id']} · Préstamo: {str(r['fecha_prestamo'])[:10]}"
        f" · Devolución: {str(r['fecha_retorno'])[:10]}"
    )
    return titulo, detalle


# ---------- Datos de cada módulo ----------
# Cada campo es: (columna, nombre en pantalla, texto al editar, tipo)
MODULOS = {
    "libros": {
        "tabla": "libros",
        "modelo": Libros,
        "etiqueta": "Libros",
        "plural": "Libros",
        "buscador": "BUSCAR POR NOMBRE",
        "campos": [
            ("titulo", "Título", "Nuevo Título", "texto_o_num"),
            ("autor", "Autor", "Nuevo Autor", "texto"),
            ("ISBN", "ISBN", "Nuevo ISBN", "entero"),
            ("anio_publicacion", "Año de publicación", "Nuevo año de publicación", "anio"),
        ],
        "construir": _construir_libro,
        "fila": _fila_libro,
    },
    "bibliotecarios": {
        "tabla": "bibliotecarios",
        "modelo": Bibliotecarios,
        "etiqueta": "Bibliotecarios",
        "plural": "Bibliotecarios",
        "buscador": "BUSCAR POR NOMBRE",
        "campos": [
            ("nombre", "Nombre(s)", "Nuevo Nombre(s)", "texto"),
            ("apellido_paterno", "Apellido paterno", "Nuevo Apellido Paterno", "texto"),
            ("apellido_materno", "Apellido materno", "Nuevo Apellido Materno", "texto"),
            ("turno", "Turno", "Nuevo Turno", "turno"),
            ("contraseña", "Contraseña", "Nueva Contraseña", "clave_num"),
        ],
        "construir": _construir_bibliotecario,
        "fila": _fila_bibliotecario,
    },
    "alumnos": {
        "tabla": "alumnos",
        "modelo": Alumnos,
        "etiqueta": "Alumnos",
        "plural": "Alumnos",
        "buscador": "BUSCAR POR NOMBRE",
        "campos": [
            ("nombre", "Nombre(s)", "Nuevo Nombre(s)", "texto"),
            ("apellido_paterno", "Apellido paterno", "Nuevo Apellido Paterno", "texto"),
            ("apellido_materno", "Apellido materno", "Nuevo Apellido Materno", "texto"),
            ("grado", "Grado", "Nuevo Grado", "entero"),
            ("grupo", "Grupo", "Nuevo Grupo", "texto"),
            ("turno", "Turno", "Nuevo Turno", "turno"),
        ],
        "construir": _construir_alumno,
        "fila": _fila_alumno,
    },
    "prestamos": {
        "tabla": "prestamos",
        "modelo": Prestamos,
        "etiqueta": "Préstamos",
        "plural": "Préstamos",
        "buscador": "BUSCAR POR LIBRO O ALUMNO",
        "campos": [
            ("Libro", "ID del libro", "Nuevo ID del libro", "id:libros"),
            ("Alumno", "ID del alumno", "Nuevo ID del alumno", "id:alumnos"),
            ("fecha_prestamo", "Fecha de préstamo", "Nueva fecha de préstamo", "fecha_hora"),
            ("fecha_retorno", "Fecha de devolución", "Nueva fecha de devolución", "fecha_solo"),
        ],
        "construir": _construir_prestamo,
        "fila": _fila_prestamo,
    },
}


class ControlLibroController:
    def __init__(self, vista):
        self.vista = vista
        self.usuario_activo = None  # Guarda quién entró al sistema
        self.modulos = MODULOS

    # ---------- Inicio y sesión ----------
    def iniciar(self):
        try:
            conexionBD.asegurar_conexion()
            Bibliotecarios.asegurar_usuario_inicial()
            self.vista.mostrar_login()
        except MySQLError as err:
            # Si no conecta, igual mostramos el login y luego el error
            self.vista.mostrar_login()
            self.vista.ventana.after(100, lambda: self.vista.mostrar_alerta(
                False,
                mensaje="No se pudo conectar a la base de datos",
                detalle=f"Revisa la conexión con 'bd_controllibro' en MySQL. Detalle: {err}",
            ))

    def iniciar_sesion(self, usuario, contrasena):
        usuario = usuario.strip()
        contrasena = contrasena.strip()

        # Que no estén vacíos
        if usuario == "" or contrasena == "":
            self.vista.mostrar_alerta(False, detalle="Escribe tu usuario y tu contraseña.")
            return

        try:
            fila = Bibliotecarios.verificar_acceso(usuario, contrasena)
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error al consultar 'bibliotecarios': {err}")
            return

        # Si no encontró nada, los datos están mal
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

    # ---------- Consultar, guardar y eliminar ----------
    def obtener_registros(self, clave, filtro=""):
        cfg = self.modulos[clave]
        try:
            return cfg["modelo"].consultar(filtro.strip())
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error al cargar registros: {err}")
            return []

    def guardar_registro(self, clave, valores, registro=None):
        cfg = self.modulos[clave]

        # Si llega un registro es porque estamos editando
        editar = registro is not None

        try:
            datos_validados = self._validar_formulario(cfg, valores, registro)

            if editar and not datos_validados:
                raise ValueError("No hay cambios para guardar.")

            # Al editar usamos los datos viejos y cambiamos solo lo nuevo
            if editar:
                completo = dict(registro)
            else:
                completo = {}
            completo.update(datos_validados)

            objeto = cfg["construir"](completo)

            if editar:
                ok = objeto.modificar(registro["id"])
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

        # Todo bien, avisamos y volvemos a la lista
        self.vista.mostrar_alerta(True, al_cerrar=lambda: self.vista.mostrar_lista(clave))

    def eliminar_registros(self, clave, ids):
        cfg = self.modulos[clave]

        if not ids:
            self.vista.mostrar_alerta(False, detalle="Selecciona al menos un registro para eliminar.")
            return

        # Un bibliotecario no puede borrarse a sí mismo
        if clave == "bibliotecarios" and self.usuario_activo:
            if self.usuario_activo["id"] in ids:
                self.vista.mostrar_alerta(
                    False, detalle="No puedes eliminar al bibliotecario con la sesión activa."
                )
                return

        try:
            for id_reg in ids:
                cfg["modelo"].eliminar(id_reg)
        except ValueError as err:
            self.vista.mostrar_alerta(False, detalle=str(err))
            return
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error de MySQL: {err}")
            return

        self.vista.mostrar_alerta(True, al_cerrar=lambda: self.vista.mostrar_lista(clave))

    # ---------- Validaciones ----------
    def _validar_formulario(self, cfg, valores, registro):
        datos = {}

        for col, etiqueta, _, tipo in cfg["campos"]:
            texto = valores[col].strip()

            # Si está vacío: al editar se salta, al crear es obligatorio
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
                # Si son solo números lo guardamos como número
                if texto.isdigit():
                    valor = int(texto)
                else:
                    valor = texto

            elif tipo == "entero" or tipo.startswith("id:"):
                if not texto.isdigit() or int(texto) <= 0:
                    raise ValueError(f"«{etiqueta}» debe ser un número entero positivo.")
                valor = int(texto)

                # En préstamos revisamos que el libro o alumno exista
                if tipo == "id:libros" and not Libros.existe(valor):
                    raise ValueError(f"No existe ningún registro con ID {valor} en «{etiqueta}».")
                if tipo == "id:alumnos" and not Alumnos.existe(valor):
                    raise ValueError(f"No existe ningún registro con ID {valor} en «{etiqueta}».")

            elif tipo == "anio":
                # Regex: tienen que ser exactamente 4 números
                if not re.fullmatch(r"\d{4}", texto):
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

                # Cambiamos la fecha al formato de MySQL
                if tipo == "fecha_hora":
                    valor = fecha.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    valor = fecha.strftime("%Y-%m-%d")

            else:
                valor = texto

            datos[col] = valor

        # Solo en préstamos: no se puede devolver antes de prestar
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

    # ---------- Cierre ----------
    @staticmethod
    def cerrar_aplicacion(ventana):
        conexionBD.cerrar_conexion()
        ventana.destroy()