from datetime import datetime, date
from mysql.connector import Error as MySQLError
import re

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

LETRAS = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"

PAT_NOMBRE = re.compile(rf"[{LETRAS}]+(?:[ '\-][{LETRAS}]+)*")
PAT_ISBN = re.compile(r"[1-9]\d{9}(?:\d{3})?")
PAT_ID = re.compile(r"[1-9]\d{0,9}")
PAT_FECHA = re.compile(r"\d{2}/\d{2}/\d{4}")

# Por nombre de columna: (patrón, mensaje que sigue a «Etiqueta»)
PATRONES = {
    # Personas
    "nombre": (PAT_NOMBRE, "solo puede contener letras, espacios, apóstrofos y guiones."),
    "apellido_paterno": (PAT_NOMBRE, "solo puede contener letras, espacios, apóstrofos y guiones."),
    "apellido_materno": (PAT_NOMBRE, "solo puede contener letras, espacios, apóstrofos y guiones."),
    "turno": (re.compile(r"MATUTINO|VESPERTINO"), "debe ser MATUTINO o VESPERTINO."),
    "contraseña": (re.compile(r"\d{4,12}"), "debe tener entre 4 y 12 dígitos numéricos."),

    # Alumnos
    "grado": (re.compile(r"[1-9]|1[0-2]"), "debe ser un número del 1 al 12."),
    "grupo": (re.compile(r"[A-Za-z0-9]{1,3}"), "debe tener de 1 a 3 letras o números (Ej. A)."),

    # Libros
    "ISBN": (PAT_ISBN, "debe tener 10 o 13 dígitos, sin guiones ni espacios."),
    "titulo": (
        re.compile(r"""\w[\w .,:;!?¡¿'"()&\-]*"""),
        "contiene caracteres no permitidos.",
    ),
    "autor": (
        re.compile(rf"[{LETRAS}][{LETRAS} .,'\-]*"),
        "solo puede contener letras, espacios, puntos, comas, apóstrofos y guiones.",
    ),
        "anio_publicacion": (re.compile(r"(?:0\d{3}|[12]\d{3})"),"debe ser un año válido de 4 dígitos (Ej. 1869 o 1967).",),


    # Préstamos
    "libro": (PAT_ISBN, "debe ser un ISBN de 10 o 13 dígitos."),
    "alumno": (PAT_ID, "debe ser un número entero positivo."),
    "fecha_prestamo": (PAT_FECHA, "debe tener el formato DD/MM/AAAA."),
    "fecha_retorno": (PAT_FECHA, "debe tener el formato DD/MM/AAAA."),
}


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
    if prestamo_activo(r):
        estado = "Activo"
    else:
        estado = "Inactivo"
    detalle = (
        f"ID {r['id']} · Préstamo: {str(r['fecha_prestamo'])[:10]}"
        f" · Devolución: {str(r['fecha_retorno'])[:10]}"
        f" · Bibliotecario: {r['bibliotecario_nombre']}"
        f" · {estado}"
    )
    return titulo, detalle

def prestamo_activo(r):
    return bool(r.get("activo", 1))


MODULOS = {
    "libros": {
        "tabla": "libros",
        "llave": "ISBN",
        "modelo": Libros,
        "etiqueta": "Libros",
        "plural": "Libros",
        "buscador": "BUSCAR POR NOMBRE",
        "campos": [
            ("ISBN", "ISBN*", "Nuevo ISBN", "isbn"),
            ("titulo", "Título*", "Nuevo Título*", "texto_o_num"),
            ("autor", "Autor*", "Nuevo Autor*", "texto"),
            ("anio_publicacion", "Año de publicación*", "Nuevo año de publicación*", "anio"),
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
            ("nombre", "Nombre(s)*", "Nuevo Nombre(s)*", "texto"),
            ("apellido_paterno", "Apellido paterno*", "Nuevo Apellido Paterno*", "texto"),
            ("apellido_materno", "Apellido materno", "Nuevo Apellido Materno", "texto"),
            ("turno", "Turno*", "Nuevo Turno*", "turno"),
            ("contraseña", "Contraseña*", "Nueva Contraseña*", "clave_num"),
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
            ("nombre", "Nombre(s)*", "Nuevo Nombre(s)*", "texto"),
            ("apellido_paterno", "Apellido paterno*", "Nuevo Apellido Paterno*", "texto"),
            ("apellido_materno", "Apellido materno", "Nuevo Apellido Materno", "texto"),
            ("grado", "Grado", "Nuevo Grado", "entero"),
            ("grupo", "Grupo", "Nuevo Grupo", "texto"),
            ("turno", "Turno*", "Nuevo Turno*", "turno"),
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
            ("libro", "ISBN del libro", "Nuevo ISBN del libro", "id:libros"),
            ("alumno", "ID del alumno", "Nuevo ID del alumno", "id:alumnos"),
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
        self.usuario_activo = None
        self.modulos = MODULOS

    def cambiar_estado_prestamo(self, registro):
        # Si estaba activo pasa a inactivo, y al revés
        if prestamo_activo(registro):
            nuevo_estado = 0
        else:
            nuevo_estado = 1

        try:
            self.modulos["prestamos"]["modelo"].cambiar_estado(registro["id"], nuevo_estado)
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error de MySQL: {err}")
            return

        # Sin alerta de éxito: solo refrescamos la lista para ver el cambio
        self.vista.mostrar_lista("prestamos") 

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
                detalle=f"Revisa la conexión con 'bd_control_libro' en MySQL. Detalle: {err}",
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

    def obtener_registros(self, clave, filtro="", estado="todos"):
        cfg = self.modulos[clave]
        try:
            registros = cfg["modelo"].consultar(filtro.strip())
        except MySQLError as err:
            self.vista.mostrar_alerta(False, detalle=f"Error al cargar registros: {err}")
            return []

        # El filtro de estado solo aplica a préstamos
        if clave == "prestamos" and estado != "todos":
            quiere_activos = estado == "activos"
            registros = [r for r in registros if prestamo_activo(r) == quiere_activos]

        return registros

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
            # Quita espacios al inicio y al final y junta los espacios repetidos
            texto = re.sub(r"\s+", " ", valores[col].strip())

            if texto == "":
                if registro is not None:
                    continue
                raise ValueError(f"El campo «{etiqueta}» es obligatorio.")

            # Validación de formato con expresiones regulares
            campo = col.rstrip("*")
            regla = PATRONES.get(campo)
            if regla:
                patron, mensaje = regla
                if campo == "turno":
                    comparar = texto.upper()
                else:
                    comparar = texto
                if not patron.fullmatch(comparar):
                    raise ValueError(f"«{etiqueta.rstrip('*')}» {mensaje}")
                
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