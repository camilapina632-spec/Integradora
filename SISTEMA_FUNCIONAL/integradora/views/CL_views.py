# Vista de ControlLibro hecha con CustomTkinter
from datetime import datetime
from pathlib import Path
import customtkinter as ctk
from PIL import Image

# Carpeta donde están las imágenes
carpeta_actual = Path(__file__).resolve().parent
if (carpeta_actual / "assets").exists():
    CARPETA_IMAGENES = carpeta_actual / "assets"
else:
    CARPETA_IMAGENES = carpeta_actual.parent / "assets"

# Colores que se usan en toda la aplicación
AZUL = "#4D58B9"
AZUL_HOVER_BARRA = "#5F6AC4"
AZUL_CLARO = "#5B9BD5"
AZUL_CLARO_HOVER = "#4A89C4"
GRIS = "#D9D9D9"
LILA = "#949FCF"
FONDO = "#FDFDFD"
TEXTO = "#111111"
BORDE_BOTON = "#8C7A5B"
FORMATO_FECHA = "%d/%m/%Y"

EJEMPLOS = {
    # Libros
    "ISBN":             "Ej. 9780307474728 (hasta 13 dígitos)",
    "titulo":           "Ej. Cien años de soledad",
    "autor":            "Ej. Gabriel García Márquez",
    "anio_publicacion": "Ej. 1967 (4 dígitos)",

    # Bibliotecarios y alumnos
    "nombre":           "Ej. María Fernanda",
    "apellido_paterno": "Ej. Hernández",
    "apellido_materno": "Ej. López",
    "contraseña":       "Solo números. Ej. 1234",
    "grado":            "Ej. 3",
    "grupo":            "Ej. A",
    "turno":            "MATUTINO o VESPERTINO",

    # Préstamos
    "libro":            "ISBN de un libro registrado. Ej. 9780307474728",
    "alumno":           "ID de un alumno registrado. Ej. 12",
    "fecha_prestamo":   "Formato DD/MM/AAAA",
    "fecha_retorno":    "Ej. 18/12/2026 (DD/MM/AAAA)",
}

# Las 4 tarjetas de la pantalla principal:
# (nombre interno, título, descripción, imagen)
TARJETAS = [
    ("libros", "Libros", "Pantalla para gestionar los libros en posesión", "biblio.jpg"),
    ("bibliotecarios", "Bibliotecarios", "Página para gestionar bibliotecarios y sus turnos", "bibliotecarios.jpg"),
    ("alumnos", "Alumnos", "Pantalla para gestionar los alumnos registrados en la biblioteca", "alumnos.jpeg"),
    ("prestamos", "Préstamos", "Pantalla para gestionar préstamos y devoluciones de libros", "prestamos.jpg"),
]

# Los pasos que se muestran en el tutorial
PASOS_TUTORIAL = [
    (
        "1. Elige una sección",
        "Desde la pantalla principal o el menú inferior entra a Libros, Bibliotecarios, Alumnos o Préstamos.",
    ),
    (
        "2. Consulta o busca los datos",
        "Cada sección muestra su lista de registros. Usa el buscador para filtrarla mientras escribes.",
    ),
    (
        "3. Agrega, edita o elimina",
        "Usa + para agregar, ✎ para editar un registro y 🗑 para elegir los registros que quieres eliminar.",
    ),
    (
        "4. Revisa el resultado",
        "Al terminar verás una alerta de éxito o de error. En el error, 'Ver información' explica qué pasó.",
    ),
]

def crear_fuente(nombre, tamano, peso="normal", subrayado=False):
    # Sirve para no repetir CTkFont en cada texto
    return ctk.CTkFont(family=nombre, size=tamano, weight=peso, underline=subrayado)


class ControlLibroView:
    def __init__(self, ventana):
        self.ventana = ventana
        self.controlador = None
        self.seccion_actual = None
        self.vista_anterior = None
        self.imagenes = []  
        self._marco_clave = None

        ventana.resizable(True, True)
        ventana.title("controlLibro")
        ventana.configure(fg_color=FONDO)
        ventana.after(0, self.maximizar_ventana)

        self.crear_barras()

        # Aquí se dibuja cada pantalla
        self.contenedor_vista = ctk.CTkFrame(
            self.ventana, fg_color=FONDO, corner_radius=0, border_width=0
        )
        self.contenedor_vista.pack(side="top", fill="both", expand=True)

    def enlazar_controlador(self, controlador):
        self.controlador = controlador

    def maximizar_ventana(self):
        # En Windows se usa "zoomed", en Linux "-zoomed"
        try:
            self.ventana.state("zoomed")
        except Exception:
            try:
                self.ventana.attributes("-zoomed", True)
            except Exception:
                pass

    # BARRAS SUPERIOR E INFERIOR
    def crear_barras(self):
        # Barra de abajo
        self.frame_inferior = ctk.CTkFrame(
            self.ventana, height=60, fg_color=AZUL, corner_radius=0, border_width=0
        )
        self.frame_inferior.pack(side="bottom", fill="x")
        self.frame_inferior.pack_propagate(False)

        # Barra de arriba
        self.frame_superior = ctk.CTkFrame(
            self.ventana, height=90, fg_color=AZUL, corner_radius=0
        )
        self.frame_superior.pack(side="top", fill="x")
        self.frame_superior.pack_propagate(False)

        # Intentamos cargar el logo. si no existe, ponemos texto
        try:
            logo = Image.open(CARPETA_IMAGENES / "logo_controllibro.png")
            self.logo_ctk = ctk.CTkImage(light_image=logo, size=(136, 80))
            texto_logo = ""
        except Exception:
            self.logo_ctk = None
            texto_logo = "ControlLibro"

        self.boton_logo = ctk.CTkButton(
            self.frame_superior,
            image=self.logo_ctk,
            text=texto_logo,
            fg_color="transparent",
            hover=False,
            text_color="#FFFFFF",
            font=crear_fuente("Roboto Mono", 20, "bold"),
            command=lambda: self.controlador.ir_inicio(),
        )
        self.boton_logo.pack(side="left", padx=20, pady=5)

        # Espacios donde se ponen el usuario, el menú y el cierre de sesión
        self.zona_usuario = ctk.CTkFrame(self.frame_superior, fg_color="transparent")
        self.zona_usuario.pack(side="right", padx=24)

        self.zona_nav = ctk.CTkFrame(self.frame_inferior, fg_color="transparent")
        self.zona_nav.pack(side="left", padx=24)

        self.zona_sesion = ctk.CTkFrame(self.frame_inferior, fg_color="transparent")
        self.zona_sesion.pack(side="right", padx=24)

    def actualizar_marco(self):
        # Borramos lo que había en las barras para dibujarlo de nuevo
        for zona in (self.zona_usuario, self.zona_nav, self.zona_sesion):
                    usuario = None
        if self.controlador:
            usuario = self.controlador.usuario_activo

        # Si nada cambió (mismo usuario y misma sección), no tocamos las barras
        clave_marco = (usuario["id"] if usuario else None, self.seccion_actual)
        if clave_marco == self._marco_clave:
            return
        self._marco_clave = clave_marco

        # Borramos lo que había en las barras para dibujarlo de nuevo
        for zona in (self.zona_usuario, self.zona_nav, self.zona_sesion):
            for widget in zona.winfo_children():
                widget.destroy()

        usuario = None
        if self.controlador:
            usuario = self.controlador.usuario_activo

        # Nombre del usuario
        if usuario:
            ctk.CTkLabel(
                self.zona_usuario,
                text=usuario["nombre"],
                font=crear_fuente("Montserrat", 14),
                text_color="#FFFFFF",
            ).pack(side="left", padx=(0, 12))

        # Botón de ayuda
        ctk.CTkButton(
            self.zona_usuario,
            text="?",
            width=32,
            height=32,
            corner_radius=16,
            fg_color="#FFFFFF",
            hover_color="#E5E7EB",
            text_color=AZUL,
            font=crear_fuente("Roboto Mono", 16, "bold"),
            command=self.mostrar_tutorial,
        ).pack(side="left")

        # Si no hay sesión iniciada, no mostramos más
        if not usuario:
            return

        # Botones del menú de abajo (todos menos la sección donde ya estamos)
        modulos = self.controlador.modulos
        if self.seccion_actual in modulos or self.seccion_actual == "tutorial":
            for clave in modulos:
                if clave == self.seccion_actual:
                    continue
                ctk.CTkButton(
                    self.zona_nav,
                    text=modulos[clave]["etiqueta"],
                    width=80,
                    fg_color="transparent",
                    hover_color=AZUL_HOVER_BARRA,
                    text_color="#FFFFFF",
                    font=crear_fuente("Montserrat", 14),
                    command=lambda c=clave: self.mostrar_lista(c),
                ).pack(side="left", padx=4)

        # Botón de cerrar sesión
        ctk.CTkButton(
            self.zona_sesion,
            text="Cerrar sesión",
            width=110,
            fg_color="transparent",
            hover_color=AZUL_HOVER_BARRA,
            text_color="#FFFFFF",
            font=crear_fuente("Montserrat", 14, "bold", subrayado=True),
            command=lambda: self.controlador.cerrar_sesion(),
        ).pack(side="right")

    # FUNCIONES DE AYUDA
    def limpiar_vista(self):
        # Quitamos el contenedor viejo de la vista al instante
        viejo = self.contenedor_vista
        viejo.pack_forget()

        # Creamos uno nuevo (todavía sin mostrar) donde se dibujará la pantalla
        self.contenedor_vista = ctk.CTkFrame(
            self.ventana, fg_color=FONDO, corner_radius=0, border_width=0
        )
        # Se muestra hasta que termine de armarse toda la pantalla
        self.ventana.after_idle(self._mostrar_contenedor, self.contenedor_vista)

        # El viejo se destruye después, ya sin que se vea
        self.ventana.after(50, viejo.destroy)

    def _mostrar_contenedor(self, contenedor):
        if contenedor is self.contenedor_vista:
            contenedor.pack(side="top", fill="both", expand=True)

    def preparar_pantalla(self, seccion=None, recordar=None):
        self.limpiar_vista()
        self.seccion_actual = seccion
        if recordar:
            self.vista_anterior = recordar
        self.actualizar_marco()

    def boton_blanco(self, padre, texto, comando, ancho=110):
        return ctk.CTkButton(
            padre,
            text=texto,
            width=ancho,
            height=32,
            fg_color="#FFFFFF",
            hover_color="#E5E7EB",
            text_color=TEXTO,
            border_width=1,
            border_color=BORDE_BOTON,
            corner_radius=16,
            font=crear_fuente("Montserrat", 13),
            command=comando,
        )

    def boton_azul(self, padre, texto, comando, ancho=110):
        return ctk.CTkButton(
            padre,
            text=texto,
            width=ancho,
            height=32,
            fg_color=AZUL_CLARO,
            hover_color=AZUL_CLARO_HOVER,
            text_color="#FFFFFF",
            corner_radius=16,
            font=crear_fuente("Montserrat", 13, "bold"),
            command=comando,
        )

    def poner_titulo(self, texto):
        ctk.CTkLabel(
            self.contenedor_vista,
            text=texto,
            font=crear_fuente("Roboto Mono", 28, "bold"),
            text_color=TEXTO,
        ).pack(side="top", pady=(18, 12))

    def crear_panel(self, margen=80):
        panel = ctk.CTkFrame(
            self.contenedor_vista,
            fg_color=GRIS,
            border_width=1,
            border_color=AZUL,
            corner_radius=4,
        )
        panel.pack(side="top", fill="both", expand=True, padx=margen, pady=(0, 20))
        return panel

    def hacer_clicable(self, widget, comando):
        # Hace que este widget responda al clic
        widget.bind("<Button-1>", lambda evento: comando(), add="+")
        try:
            widget.configure(cursor="hand2")
        except Exception:
            pass

    def mostrar_alerta(self, exito, mensaje=None, detalle=None, al_cerrar=None):
        ventana_alerta = ctk.CTkToplevel(self.ventana)
        if exito:
            ventana_alerta.title("Éxito")
        else:
            ventana_alerta.title("Error")
        ventana_alerta.configure(fg_color=FONDO)
        ventana_alerta.resizable(False, False)

        # La centramos respecto a la ventana principal
        ancho = 480
        alto = 250
        self.ventana.update_idletasks()
        x = self.ventana.winfo_rootx() + (self.ventana.winfo_width() - ancho) // 2
        y = self.ventana.winfo_rooty() + (self.ventana.winfo_height() - alto) // 2
        ventana_alerta.geometry(f"{ancho}x{alto}+{x}+{y}")
        ventana_alerta.transient(self.ventana)

        def cerrar():
            try:
                ventana_alerta.grab_release()
            except Exception:
                pass
            ventana_alerta.destroy()
            if al_cerrar:
                al_cerrar()

        # Si cierran con la X, hace lo mismo que el botón Continuar
        ventana_alerta.protocol("WM_DELETE_WINDOW", cerrar)

        tarjeta = ctk.CTkFrame(
            ventana_alerta, fg_color=GRIS, border_width=1, border_color=AZUL, corner_radius=4
        )
        tarjeta.pack(fill="both", expand=True, padx=16, pady=16)

        self.boton_azul(tarjeta, "Continuar", cerrar, 130).pack(side="bottom", pady=(0, 20))

        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(side="top", pady=(28, 6))

        # Círculo verde si salió bien, rojo si hubo error
        if exito:
            color_circulo = "#16A34A"
        else:
            color_circulo = "#DC2626"
        ctk.CTkLabel(
            fila,
            text="●",
            font=crear_fuente("Montserrat", 18),
            text_color=color_circulo,
        ).pack(side="left", padx=(0, 8))

        # Si no nos dan un mensaje, usamos uno por defecto
        if mensaje is None:
            if exito:
                mensaje = "Acción realizada con éxito"
            else:
                mensaje = "No se pudo realizar la acción"
        ctk.CTkLabel(
            fila,
            text=mensaje,
            font=crear_fuente("Montserrat", 16, "bold"),
            text_color=TEXTO,
        ).pack(side="left")

        # En los errores, mostramos un botón para ver más información
        if not exito and detalle:
            etiqueta_detalle = ctk.CTkLabel(
                tarjeta,
                text=detalle,
                wraplength=400,
                justify="center",
                font=crear_fuente("Montserrat", 12),
                text_color="#333333",
            )
            detalle_visible = {"valor": False}

            def alternar_detalle():
                if detalle_visible["valor"]:
                    etiqueta_detalle.pack_forget()
                    boton_detalle.configure(text="Ver información")
                else:
                    etiqueta_detalle.pack(side="top", pady=(0, 8), before=boton_detalle)
                    boton_detalle.configure(text="Ocultar información")
                detalle_visible["valor"] = not detalle_visible["valor"]

            boton_detalle = ctk.CTkButton(
                tarjeta,
                text="Ver información",
                height=20,
                fg_color="transparent",
                hover=False,
                text_color=AZUL,
                font=crear_fuente("Montserrat", 12, subrayado=True),
                command=alternar_detalle,
            )
            boton_detalle.pack(side="top")

        def tomar_foco():
            # Bloquea la ventana de atrás hasta cerrar la alerta
            try:
                ventana_alerta.lift()
                ventana_alerta.focus_force()
                ventana_alerta.grab_set()
                ventana_alerta.after(150, tomar_foco)
                ventana_alerta.focus_force()
                ventana_alerta.grab_set()
            except Exception as error:
                    print("No se pudo enfocar la alerta:", error)

    def mostrar_confirmacion(self, mensaje, detalle=None, al_confirmar=None, texto_confirmar="Continuar"):
        ventana_conf = ctk.CTkToplevel(self.ventana)
        ventana_conf.title("Confirmar")
        ventana_conf.configure(fg_color=FONDO)
        ventana_conf.resizable(False, False)

        # La centramos respecto a la ventana principal
        ancho = 480
        alto = 250
        self.ventana.update_idletasks()
        x = self.ventana.winfo_rootx() + (self.ventana.winfo_width() - ancho) // 2
        y = self.ventana.winfo_rooty() + (self.ventana.winfo_height() - alto) // 2
        ventana_conf.geometry(f"{ancho}x{alto}+{x}+{y}")
        ventana_conf.transient(self.ventana)

        def cerrar():
            try:
                ventana_conf.grab_release()
            except Exception:
                pass
            ventana_conf.destroy()

        def confirmar():
            cerrar()
            if al_confirmar:
                al_confirmar()

        # Cerrar con la X equivale a cancelar
        ventana_conf.protocol("WM_DELETE_WINDOW", cerrar)

        tarjeta = ctk.CTkFrame(
            ventana_conf, fg_color=GRIS, border_width=1, border_color=AZUL, corner_radius=4
        )
        tarjeta.pack(fill="both", expand=True, padx=16, pady=16)

        botones = ctk.CTkFrame(tarjeta, fg_color="transparent")
        botones.pack(side="bottom", pady=(0, 20))
        self.boton_blanco(botones, "Cancelar", cerrar, 130).pack(side="left", padx=10)
        self.boton_azul(botones, texto_confirmar, confirmar, 130).pack(side="left", padx=10)

        fila = ctk.CTkFrame(tarjeta, fg_color="transparent")
        fila.pack(side="top", pady=(28, 6))
        ctk.CTkLabel(
            fila, text="●", font=crear_fuente("Montserrat", 18), text_color="#F59E0B"
        ).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            fila, text=mensaje, font=crear_fuente("Montserrat", 16, "bold"), text_color=TEXTO
        ).pack(side="left")

        if detalle:
            ctk.CTkLabel(
                tarjeta,
                text=detalle,
                font=crear_fuente("Montserrat", 13),
                text_color="#555555",
                wraplength=400,
            ).pack(side="top", pady=(4, 0))

        # Bloquea la ventana principal hasta que respondan
        ventana_conf.lift()
        ventana_conf.after(100, lambda: ventana_conf.grab_set())
        
    def cerrar(self, ventana_alerta, al_cerrar=None):
        try:
            ventana_alerta.grab_release()
        except Exception:
            pass
        ventana_alerta.destroy()
        self.alerta_abierta = None
        if al_cerrar:
            al_cerrar()
    # PANTALLA: INICIO DE SESIÓN
    def mostrar_login(self):
        self.preparar_pantalla(None, recordar=self.mostrar_login)

        tarjeta_login = ctk.CTkFrame(
            self.contenedor_vista,
            width=490,
            height=490,
            fg_color=GRIS,
            border_width=1,
            border_color=AZUL,
            corner_radius=6,
        )
        tarjeta_login.pack(expand=True)
        tarjeta_login.pack_propagate(False)

        # Cuadro redondeado con el título
        cuadro_titulo = ctk.CTkFrame(
            tarjeta_login,
            width=350,
            height=60,
            fg_color=GRIS,
            border_width=2,
            border_color=AZUL,
            corner_radius=100,
        )
        cuadro_titulo.pack(side="top", pady=(42, 24))
        cuadro_titulo.pack_propagate(False)
        ctk.CTkLabel(
            cuadro_titulo,
            text="INICIAR SESION",
            font=crear_fuente("Roboto Mono", 25),
            text_color=TEXTO,
        ).pack(expand=True)

        fuente_etiqueta = crear_fuente("Montserrat", 16)
        fuente_entrada = crear_fuente("Montserrat", 15)

        # Campo de usuario
        ctk.CTkLabel(
            tarjeta_login, text="usuario", font=fuente_etiqueta, text_color=TEXTO
        ).pack(side="top", pady=(0, 6))
        self.entrada_usuario = ctk.CTkEntry(
            tarjeta_login,
            width=310,
            height=42,
            fg_color=LILA,
            text_color=TEXTO,
            border_width=1,
            border_color=AZUL,
            corner_radius=16,
            font=fuente_entrada,
        )
        self.entrada_usuario.pack(side="top", pady=(0, 18))

        # Campo de contraseña (show="*" oculta lo que se escribe)
        ctk.CTkLabel(
            tarjeta_login, text="contraseña", font=fuente_etiqueta, text_color=TEXTO
        ).pack(side="top", pady=(0, 6))
        self.entrada_contrasena = ctk.CTkEntry(
            tarjeta_login,
            width=310,
            height=42,
            fg_color=LILA,
            text_color=TEXTO,
            border_width=1,
            border_color=AZUL,
            corner_radius=16,
            font=fuente_entrada,
            show="*",
        )
        self.entrada_contrasena.pack(side="top", pady=(0, 6))

        ctk.CTkLabel(
            tarjeta_login,
            text="Respeta las mayúsculas y evita espacios al inicio o al final.",
            font=crear_fuente("Roboto Mono", 10),
            text_color="#222121",
        ).pack(side="top", pady=(0, 22))

        self.boton_ingresar = ctk.CTkButton(
            tarjeta_login,
            text="ingresar",
            width=165,
            height=34,
            fg_color=AZUL_CLARO,
            hover_color=AZUL_CLARO_HOVER,
            text_color="#FFFFFF",
            border_width=1,
            border_color=AZUL,
            corner_radius=14,
            font=crear_fuente("Roboto Mono", 14, "bold"),
            command=self.intentar_ingresar,
        )
        self.boton_ingresar.pack(side="top")

        # Con Enter también se inicia sesión
        self.entrada_usuario.bind("<Return>", lambda evento: self.intentar_ingresar())
        self.entrada_contrasena.bind("<Return>", lambda evento: self.intentar_ingresar())
        self.entrada_usuario.focus()

    def intentar_ingresar(self):
        usuario = self.entrada_usuario.get()
        contrasena = self.entrada_contrasena.get()
        self.controlador.iniciar_sesion(usuario, contrasena)

    # PANTALLA: PRINCIPAL
    def mostrar_principal(self):
        self.preparar_pantalla(None, recordar=self.mostrar_principal)

        usuario = self.controlador.usuario_activo
        if usuario:
            nombre = usuario["nombre"]
        else:
            nombre = ""

        ctk.CTkLabel(
            self.contenedor_vista,
            text=f"Bienvenido {nombre}...",
            font=("Roboto Mono", 36, "bold"),
            text_color=TEXTO,
        ).pack(side="top", pady=(10, 25))

        self.boton_ver_tutorial = self.boton_blanco(
            self.contenedor_vista, "Ver tutorial", self.mostrar_tutorial, 130
        )
        self.boton_ver_tutorial.pack(side="bottom", anchor="w", padx=24, pady=16)

        # Cuadrícula con las 4 tarjetas
        cuadricula = ctk.CTkFrame(self.contenedor_vista, fg_color=FONDO)
        cuadricula.pack(fill="both", expand=True)
        cuadricula.grid_rowconfigure(0, weight=1)
        for columna in range(len(TARJETAS)):
            cuadricula.grid_columnconfigure(columna, weight=1, uniform="tarjeta")

        self.imagenes = []
        columna = 0
        for clave, titulo, descripcion, archivo in TARJETAS:
            tarjeta = ctk.CTkFrame(
                cuadricula, fg_color=AZUL_CLARO, corner_radius=12, border_width=0
            )
            tarjeta.grid(row=0, column=columna, sticky="nsew", padx=10, pady=10)
            columna = columna + 1

            # Aquí guardamos todo lo que debe responder al clic
            widgets_clicables = [tarjeta]

            # Imagen de la tarjeta (si falla, ponemos un cuadro gris)
            try:
                imagen_pil = Image.open(CARPETA_IMAGENES / archivo)
                imagen = ctk.CTkImage(light_image=imagen_pil, dark_image=imagen_pil, size=(270, 160))
                self.imagenes.append(imagen)
                etiqueta_imagen = ctk.CTkLabel(tarjeta, image=imagen, text="", corner_radius=8)
                etiqueta_imagen.pack(pady=(16, 12), padx=14)
                widgets_clicables.append(etiqueta_imagen)
            except Exception:
                cuadro_gris = ctk.CTkFrame(
                    tarjeta, width=270, height=160, fg_color="#CBD5E1", corner_radius=8
                )
                cuadro_gris.pack(pady=(16, 12), padx=14)
                cuadro_gris.pack_propagate(False)
                widgets_clicables.append(cuadro_gris)

            etiqueta_titulo = ctk.CTkLabel(
                tarjeta,
                text=titulo,
                font=crear_fuente("Montserrat", 25, "bold"),
                text_color="#1E3A8A",
            )
            etiqueta_titulo.pack(pady=(0, 8))
            widgets_clicables.append(etiqueta_titulo)

            # Descripción en un textbox para que el texto se ajuste y quede centrado
            texto_descripcion = ctk.CTkTextbox(
                tarjeta,
                width=220,
                height=95,
                fg_color=AZUL_CLARO,
                text_color="#FFFFFF",
                border_width=0,
                font=crear_fuente("Montserrat", 16, "bold"),
                wrap="word",
                activate_scrollbars=False,
            )
            texto_descripcion.insert("1.0", descripcion)
            texto_descripcion.tag_config("centrado", justify="center")
            texto_descripcion.tag_add("centrado", "1.0", "end")
            texto_descripcion.configure(state="disabled")
            texto_descripcion.pack(padx=20, pady=(0, 10))
            widgets_clicables.append(texto_descripcion)

            # Todo lo de la tarjeta abre la sección al hacer clic
            comando = lambda c=clave: self.mostrar_lista(c)
            for widget in widgets_clicables:
                self.hacer_clicable(widget, comando)

    # PANTALLA: LISTA DE REGISTROS
    def crear_fila_registro(self, padre, cfg, registro):
        # Dibuja una fila con el texto principal y el secundario del registro
        tarjeta = ctk.CTkFrame(padre, fg_color="#FFFFFF", corner_radius=2, border_width=0)
        tarjeta.pack(side="top", fill="x", padx=8, pady=6)

        bloque = ctk.CTkFrame(tarjeta, fg_color="transparent")
        bloque.pack(side="left", fill="x", expand=True, padx=16, pady=10)

        texto_principal, texto_secundario = cfg["fila"](registro)
        ctk.CTkLabel(
            bloque,
            text=texto_principal,
            font=crear_fuente("Montserrat", 15, "bold"),
            text_color=TEXTO,
            anchor="w",
        ).pack(side="top", anchor="w")
        ctk.CTkLabel(
            bloque,
            text=texto_secundario,
            font=crear_fuente("Montserrat", 12),
            text_color="#333333",
            anchor="w",
        ).pack(side="top", anchor="w", pady=(2, 0))
        return tarjeta

    def mostrar_lista(self, clave):
        cfg = self.controlador.modulos[clave]
        self.preparar_pantalla(clave, recordar=lambda: self.mostrar_lista(clave))
        self.poner_titulo(f"Gestion de {cfg['plural']}")
        panel = self.crear_panel()

        # Barra con buscador y botones
        barra = ctk.CTkFrame(panel, fg_color="transparent")
        barra.pack(side="top", fill="x", padx=24, pady=(18, 14))
        self.filtro_estado = "todos"

        self.entrada_busqueda = ctk.CTkEntry(
            barra,
            placeholder_text=cfg["buscador"],
            height=34,
            fg_color=LILA,
            text_color=TEXTO,
            placeholder_text_color="#222222",
            border_width=0,
            corner_radius=16,
            font=crear_fuente("Roboto Mono", 12, "bold"),
        )
        self.entrada_busqueda.pack(side="left", fill="x", expand=True, padx=(120, 16))

        if clave == "prestamos":
            self.boton_estado = ctk.CTkButton(
                barra,
                text="Todos",
                width=96,
                height=36,
                fg_color="#FFFFFF",
                hover_color="#E5E7EB",
                text_color=TEXTO,
                border_width=1,
                border_color=BORDE_BOTON,
                corner_radius=18,
                font=crear_fuente("Montserrat", 12, "bold"),
                command=lambda: self.cambiar_filtro_estado(clave),
            )
            self.boton_estado.pack(side="left", padx=(0, 8))

        self.boton_eliminar = ctk.CTkButton(
            barra,
            text="🗑",
            width=36,
            height=36,
            fg_color="#FFFFFF",
            hover_color="#E5E7EB",
            text_color=TEXTO,
            border_width=1,
            border_color=BORDE_BOTON,
            corner_radius=18,
            command=lambda: self.mostrar_eliminar(clave),
        )
        self.boton_eliminar.pack(side="left", padx=(0, 8))

        self.boton_agregar = ctk.CTkButton(
            barra,
            text="+",
            width=36,
            height=36,
            fg_color="#FFFFFF",
            hover_color="#E5E7EB",
            text_color=TEXTO,
            border_width=1,
            border_color=BORDE_BOTON,
            corner_radius=18,
            font=crear_fuente("Roboto Mono", 18, "bold"),
            command=lambda: self.mostrar_formulario(clave),
        )
        self.boton_agregar.pack(side="left")

        # Zona con scroll donde van los registros
        self.lista_frame = ctk.CTkScrollableFrame(panel, fg_color="transparent")
        self.lista_frame.pack(side="top", fill="both", expand=True, padx=16, pady=(0, 16))

        # Cada vez que se escribe en el buscador, se actualiza la lista
        self.entrada_busqueda.bind("<KeyRelease>", lambda evento: self.llenar_lista(clave))
        self.llenar_lista(clave)

    def llenar_lista(self, clave):
        cfg = self.controlador.modulos[clave]

        # Primero borramos lo que había
        for widget in self.lista_frame.winfo_children():
            widget.destroy()

        texto_buscado = self.entrada_busqueda.get()
        registros = self.controlador.obtener_registros(clave, texto_buscado, self.filtro_estado)

        if not registros:
            ctk.CTkLabel(
                self.lista_frame,
                text="Sin registros",
                font=crear_fuente("Montserrat", 14),
                text_color="#555555",
            ).pack(pady=30)
            return

        for registro in registros:
            fila = self.crear_fila_registro(self.lista_frame, cfg, registro)

            # Botón de editar
            ctk.CTkButton(
                fila,
                text="✎",
                width=34,
                height=34,
                fg_color="transparent",
                hover_color="#F3F4F6",
                text_color=TEXTO,
                font=crear_fuente("Montserrat", 18),
                command=lambda r=registro: self.mostrar_formulario(clave, r),
            ).pack(side="right", padx=14)

            # Solo los préstamos tienen botón de estado
            if clave == "prestamos":
                if registro.get("activo", 1):
                    texto_estado = "Activo"
                    color_estado = "#16A34A"
                    color_hover = "#15803D"
                else:
                    texto_estado = "Inactivo"
                    color_estado = "#6B7280"
                    color_hover = "#4B5563"

                ctk.CTkButton(
                    fila,
                    text=texto_estado,
                    width=90,
                    height=28,
                    corner_radius=14,
                    fg_color=color_estado,
                    hover_color=color_hover,
                    text_color="#FFFFFF",
                    font=crear_fuente("Montserrat", 12, "bold"),
                    command=lambda r=registro: self.confirmar_cambio_estado(r),
                ).pack(side="right", padx=(0, 4))

    def cambiar_filtro_estado(self, clave):
        # Cada clic pasa al siguiente: Todos -> Activos -> Inactivos -> Todos
        orden = ["todos", "activos", "inactivos"]
        textos = {"todos": "Todos", "activos": "Activos", "inactivos": "Inactivos"}
        siguiente = (orden.index(self.filtro_estado) + 1) % len(orden)
        self.filtro_estado = orden[siguiente]
        self.boton_estado.configure(text=textos[self.filtro_estado])
        self.llenar_lista(clave)

    # PANTALLA: FORMULARIO PARA AGREGAR O EDITAR
    def mostrar_formulario(self, clave, registro=None):
        cfg = self.controlador.modulos[clave]

        # Si recibimos un registro, estamos editando; si no, agregando
        editar = registro is not None

        self.preparar_pantalla(clave)
        if editar:
            self.poner_titulo(f"Editar {cfg['plural']}")
        else:
            self.poner_titulo(f"Agregar {cfg['plural']}")
        panel = self.crear_panel(margen=160)

        botones = ctk.CTkFrame(panel, fg_color="transparent")
        botones.pack(side="bottom", pady=(8, 18))
        zona = ctk.CTkScrollableFrame(panel, fg_color="transparent")
        zona.pack(side="top", fill="both", expand=True, padx=16, pady=(16, 0))

        entradas = {}  # Aquí guardamos cada campo para leerlo después
        for columna, etiqueta, etiqueta_nueva, tipo in cfg["campos"]:
            if editar:
                texto_etiqueta = etiqueta_nueva
            else:
                texto_etiqueta = etiqueta

            ctk.CTkLabel(
                zona,
                text=texto_etiqueta,
                font=crear_fuente("Montserrat", 14),
                text_color=TEXTO,
            ).pack(pady=(8, 3))

            # Al editar, mostramos el valor actual como texto de ayuda
            texto_ayuda = EJEMPLOS.get(columna, "")
            if editar:
                valor_actual = str(registro.get(columna, ""))
                if tipo == "fecha_hora" or tipo == "fecha_solo":
                    if len(valor_actual) >= 10:
                        try:
                            fecha = datetime.strptime(valor_actual[:10], "%Y-%m-%d")
                            valor_actual = fecha.strftime(FORMATO_FECHA)
                        except ValueError:
                            pass
                texto_ayuda = valor_actual

            entrada = ctk.CTkEntry(
                zona,
                width=460,
                height=34,
                fg_color="#FFFFFF",
                text_color=TEXTO,
                border_width=1,
                border_color=AZUL,
                corner_radius=4,
                font=crear_fuente("Montserrat", 13),
                placeholder_text=texto_ayuda,
                placeholder_text_color="#8A8A8A",
            )
            entrada.pack()

            # Valores que se ponen solos al agregar
            if not editar:
                if tipo == "fecha_hora":
                    entrada.insert(0, datetime.now().strftime(FORMATO_FECHA))
                elif tipo == "turno":
                    entrada.insert(0, "MATUTINO")

            entradas[columna] = entrada

            # Menú desplegable directamente en el campo ISBN de préstamos
            if clave == "prestamos" and columna == "libro":
                self._activar_desplegable_libro(entrada)

            # Menú desplegable directamente en el campo ID de alumno de préstamos
            if clave == "prestamos" and columna == "alumno":
                self._activar_desplegable_alumno(entrada)


        if editar:
            texto_boton = "Actualizar"
        else:
            texto_boton = "Agregar"

        self.boton_blanco(botones, "Cancelar", lambda: self.mostrar_lista(clave)).pack(side="left", padx=10)
        self.boton_azul(botones, texto_boton, lambda: self.guardar(clave, entradas, registro, editar)).pack(side="left", padx=10)

    def _activar_desplegable_libro(self, entrada_isbn):
        libros_cache = self.controlador.obtener_registros("libros", "")
        estado = {
            "popup": None,
            "marco": None,
            "job": None,
            "binding_global": None,
        }

        def cancelar_job():
            if estado["job"] is not None:
                try:
                    self.ventana.after_cancel(estado["job"])
                except Exception:
                    pass
                estado["job"] = None

        def ocultar_popup():
            cancelar_job()
            popup = estado["popup"]
            if popup is not None and popup.winfo_exists():
                popup.withdraw()

        def seleccionar_libro(libro):
            entrada_isbn.delete(0, "end")
            entrada_isbn.insert(0, str(libro["ISBN"]))
            ocultar_popup()

        def asegurar_popup():
            popup = estado["popup"]
            if popup is not None and popup.winfo_exists():
                return popup, estado["marco"]

            popup = ctk.CTkToplevel(self.ventana)
            popup.overrideredirect(True)
            popup.configure(fg_color=AZUL)
            popup.transient(self.ventana)
            popup.withdraw()

            marco = ctk.CTkScrollableFrame(
                popup,
                fg_color="#FFFFFF",
                corner_radius=4,
            )
            marco.pack(fill="both", expand=True, padx=1, pady=1)

            estado["popup"] = popup
            estado["marco"] = marco
            return popup, marco

        def filtrar_libros(texto):
            t = texto.strip().lower()
            if not t:
                return libros_cache[:8]
            return [
                lib for lib in libros_cache
                if t in str(lib.get("titulo", "")).lower()
                or t in str(lib.get("autor", "")).lower()
                or t in str(lib.get("ISBN", "")).lower()
                or t in str(lib.get("anio_publicacion", "")).lower()
            ][:8]

        def renderizar_menu():
            estado["job"] = None
            if not entrada_isbn.winfo_exists():
                return

            coincidencias = filtrar_libros(entrada_isbn.get())
            if not coincidencias:
                ocultar_popup()
                return

            self.ventana.update_idletasks()
            popup, marco = asegurar_popup()

            for widget in marco.winfo_children():
                widget.destroy()

            for libro in coincidencias:
                texto = f"{libro['titulo']} · {libro['autor']} ({libro['ISBN']})"
                ctk.CTkButton(
                    marco,
                    text=texto,
                    anchor="w",
                    height=30,
                    fg_color="#F9FAFB",
                    hover_color=LILA,
                    text_color=TEXTO,
                    corner_radius=4,
                    font=crear_fuente("Montserrat", 12),
                    command=lambda l=libro: seleccionar_libro(l),
                ).pack(fill="x", padx=2, pady=1)

            ancho = entrada_isbn.winfo_width() or 460
            alto = min(len(coincidencias) * 34 + 10, 210)
            x = entrada_isbn.winfo_rootx()
            y = entrada_isbn.winfo_rooty() + entrada_isbn.winfo_height() + 2

            popup.geometry(f"{ancho}x{alto}+{x}+{y}")
            popup.deiconify()
            popup.lift()

        def programar_render(_evento=None):
            cancelar_job()
            estado["job"] = self.ventana.after(100, renderizar_menu)

        def clic_fuera(evento):
            popup = estado["popup"]
            if popup is None or not popup.winfo_exists() or not popup.winfo_viewable():
                return

            widget = evento.widget
            if widget is entrada_isbn._entry or widget is entrada_isbn:
                return

            px, py = popup.winfo_rootx(), popup.winfo_rooty()
            pw, ph = popup.winfo_width(), popup.winfo_height()
            if not (px <= evento.x_root <= px + pw and py <= evento.y_root <= py + ph):
                ocultar_popup()

        def destruir_todo(_evento=None):
            cancelar_job()
            if estado["binding_global"] is not None:
                try:
                    self.ventana.unbind_all("<Button-1>", estado["binding_global"])
                except Exception:
                    pass
                estado["binding_global"] = None
            popup = estado["popup"]
            estado["popup"] = None
            estado["marco"] = None
            if popup is not None and popup.winfo_exists():
                popup.destroy()

        estado["binding_global"] = self.ventana.bind_all("<Button-1>", clic_fuera, add="+")
        entrada_isbn.bind("<FocusIn>", programar_render, add="+")
        entrada_isbn.bind("<KeyRelease>", programar_render, add="+")
        entrada_isbn.bind("<Escape>", lambda _e: ocultar_popup(), add="+")
        self.contenedor_vista.bind("<Destroy>", destruir_todo, add="+")

    def guardar(self, clave, entradas, registro, editar):
        valores = {}
        for columna in entradas:
            valores[columna] = entradas[columna].get()

        if editar:
            self.mostrar_confirmacion(
                "¿Guardar los cambios?",
                "Se actualizará el registro seleccionado.",
                lambda: self.controlador.guardar_registro(clave, valores, registro),
                "Actualizar",
            )
        else:
            self.controlador.guardar_registro(clave, valores, registro)

    def _activar_desplegable_alumno(self, entrada_alumno):
        alumnos_cache = self.controlador.obtener_registros("alumnos", "")
        estado = {
            "popup": None,
            "marco": None,
            "job": None,
            "binding_global": None,
        }

        def cancelar_job():
            if estado["job"] is not None:
                try:
                    self.ventana.after_cancel(estado["job"])
                except Exception:
                    pass
                estado["job"] = None

        def ocultar_popup():
            cancelar_job()
            popup = estado["popup"]
            if popup is not None and popup.winfo_exists():
                popup.withdraw()

        def seleccionar_alumno(alumno):
            entrada_alumno.delete(0, "end")
            entrada_alumno.insert(0, str(alumno["id"]))
            ocultar_popup()

        def asegurar_popup():
            popup = estado["popup"]
            if popup is not None and popup.winfo_exists():
                return popup, estado["marco"]

            popup = ctk.CTkToplevel(self.ventana)
            popup.overrideredirect(True)
            popup.configure(fg_color=AZUL)
            popup.transient(self.ventana)
            popup.withdraw()

            marco = ctk.CTkScrollableFrame(
                popup,
                fg_color="#FFFFFF",
                corner_radius=4,
            )
            marco.pack(fill="both", expand=True, padx=1, pady=1)

            estado["popup"] = popup
            estado["marco"] = marco
            return popup, marco

        def nombre_alumno(alu):
            partes = [
                str(alu.get("nombre", "")).strip(),
                str(alu.get("apellido_paterno", "")).strip(),
                str(alu.get("apellido_materno", "")).strip(),
            ]
            return " ".join(p for p in partes if p)

        def filtrar_alumnos(texto):
            t = texto.strip().lower()
            if not t:
                return alumnos_cache[:8]
            return [
                alu for alu in alumnos_cache
                if t in nombre_alumno(alu).lower()
                or t in str(alu.get("id", "")).lower()
                or t in str(alu.get("grado", "")).lower()
                or t in str(alu.get("grupo", "")).lower()
                or t in str(alu.get("turno", "")).lower()
            ][:8]

        def renderizar_menu():
            estado["job"] = None
            if not entrada_alumno.winfo_exists():
                return

            coincidencias = filtrar_alumnos(entrada_alumno.get())
            if not coincidencias:
                ocultar_popup()
                return

            self.ventana.update_idletasks()
            popup, marco = asegurar_popup()

            for widget in marco.winfo_children():
                widget.destroy()

            for alu in coincidencias:
                nombre = nombre_alumno(alu)
                grado = alu.get("grado", "")
                grupo = alu.get("grupo", "")
                turno = alu.get("turno", "")
                detalle_grupo = f"{grado}°{grupo}" if grado or grupo else ""
                extra = " · ".join(p for p in (detalle_grupo, turno) if p)
                texto = f"{nombre} (ID: {alu['id']})" + (f" · {extra}" if extra else "")

                ctk.CTkButton(
                    marco,
                    text=texto,
                    anchor="w",
                    height=30,
                    fg_color="#F9FAFB",
                    hover_color=LILA,
                    text_color=TEXTO,
                    corner_radius=4,
                    font=crear_fuente("Montserrat", 12),
                    command=lambda a=alu: seleccionar_alumno(a),
                ).pack(fill="x", padx=2, pady=1)

            ancho = entrada_alumno.winfo_width() or 460
            alto = min(len(coincidencias) * 34 + 10, 210)
            x = entrada_alumno.winfo_rootx()
            y = entrada_alumno.winfo_rooty() + entrada_alumno.winfo_height() + 2

            popup.geometry(f"{ancho}x{alto}+{x}+{y}")
            popup.deiconify()
            popup.lift()

        def programar_render(_evento=None):
            cancelar_job()
            estado["job"] = self.ventana.after(100, renderizar_menu)

        def clic_fuera(evento):
            popup = estado["popup"]
            if popup is None or not popup.winfo_exists() or not popup.winfo_viewable():
                return

            widget = evento.widget
            if widget is entrada_alumno._entry or widget is entrada_alumno:
                return

            px, py = popup.winfo_rootx(), popup.winfo_rooty()
            pw, ph = popup.winfo_width(), popup.winfo_height()
            if not (px <= evento.x_root <= px + pw and py <= evento.y_root <= py + ph):
                ocultar_popup()

        def destruir_todo(_evento=None):
            cancelar_job()
            if estado["binding_global"] is not None:
                try:
                    self.ventana.unbind_all("<Button-1>", estado["binding_global"])
                except Exception:
                    pass
                estado["binding_global"] = None
            popup = estado["popup"]
            estado["popup"] = None
            estado["marco"] = None
            if popup is not None and popup.winfo_exists():
                popup.destroy()

        estado["binding_global"] = self.ventana.bind_all("<Button-1>", clic_fuera, add="+")
        entrada_alumno.bind("<FocusIn>", programar_render, add="+")
        entrada_alumno.bind("<KeyRelease>", programar_render, add="+")
        entrada_alumno.bind("<Escape>", lambda _e: ocultar_popup(), add="+")
        self.contenedor_vista.bind("<Destroy>", destruir_todo, add="+")


    # PANTALLA: ELIMINAR REGISTROS
    def mostrar_eliminar(self, clave):
        cfg = self.controlador.modulos[clave]
        self.preparar_pantalla(clave)
        self.poner_titulo(f"Eliminar {cfg['plural']}")
        panel = self.crear_panel(margen=160)

        botones = ctk.CTkFrame(panel, fg_color="transparent")
        botones.pack(side="bottom", pady=(8, 18))
        lista = ctk.CTkScrollableFrame(panel, fg_color="transparent")
        lista.pack(side="top", fill="both", expand=True, padx=16, pady=(16, 0))

        # Guardamos la casilla de cada registro usando su id
        # Guardamos la casilla de cada registro usando su llave (id o ISBN)
        llave = cfg["llave"]
        casillas = {}
        for registro in self.controlador.obtener_registros(clave):
            fila = self.crear_fila_registro(lista, cfg, registro)
            valor = ctk.IntVar(value=0)
            casillas[registro[llave]] = valor
            ctk.CTkCheckBox(
                fila,
                text="",
                width=24,
                variable=valor,
                onvalue=1,
                offvalue=0,
                fg_color=AZUL,
                hover_color=AZUL_CLARO_HOVER,
            ).pack(side="right", padx=14)

        if not casillas:
            ctk.CTkLabel(
                lista,
                text="Sin registros",
                font=crear_fuente("Montserrat", 14),
                text_color="#555555",
            ).pack(pady=30)

        self.boton_blanco(botones, "Cancelar", lambda: self.mostrar_lista(clave)).pack(side="left", padx=10)
        self.boton_azul(botones, "Eliminar", lambda: self.eliminar(clave, casillas)).pack(side="left", padx=10)

    def eliminar(self, clave, casillas):
        ids_marcados = []
        for id_registro in casillas:
            if casillas[id_registro].get() == 1:
                ids_marcados.append(id_registro)

        # Sin selección: el controlador muestra el aviso correspondiente
        if not ids_marcados:
            self.controlador.eliminar_registros(clave, ids_marcados)
            return

        if len(ids_marcados) == 1:
            mensaje = "¿Eliminar 1 registro?"
        else:
            mensaje = f"¿Eliminar {len(ids_marcados)} registros?"

        self.mostrar_confirmacion(
            mensaje,
            "Esta acción no se puede deshacer.",
            lambda: self.controlador.eliminar_registros(clave, ids_marcados),
            "Eliminar",
        )

    def confirmar_cambio_estado(self, registro):
        if registro.get("activo", 1):
            mensaje = "¿Marcar el préstamo como inactivo?"
            detalle = "Se considerará que el préstamo ya fue cerrado."
        else:
            mensaje = "¿Marcar el préstamo como activo?"
            detalle = "Se considerará que el préstamo sigue vigente."

        self.mostrar_confirmacion(
            mensaje,
            detalle,
            lambda: self.controlador.cambiar_estado_prestamo(registro),
            "Confirmar",
        )
    # PANTALLA: TUTORIAL
    def mostrar_tutorial(self):
        usuario = None
        if self.controlador:
            usuario = self.controlador.usuario_activo

        # A dónde regresar al presionar "Listo"
        if self.vista_anterior:
            volver = self.vista_anterior
        elif usuario:
            volver = self.mostrar_principal
        else:
            volver = self.mostrar_login

        self.preparar_pantalla("tutorial")
        self.poner_titulo("Tutorial de ControlLibro")
        panel = self.crear_panel(margen=160)

        ctk.CTkLabel(
            panel,
            text="Sigue estos pasos para usar el sistema de la biblioteca.",
            font=crear_fuente("Montserrat", 14),
            text_color=TEXTO,
        ).pack(side="top", pady=(18, 10))

        for titulo_paso, texto_paso in PASOS_TUTORIAL:
            paso = ctk.CTkFrame(panel, fg_color="#FFFFFF", corner_radius=4)
            paso.pack(side="top", fill="x", padx=40, pady=5)
            ctk.CTkLabel(
                paso,
                text=titulo_paso,
                font=crear_fuente("Montserrat", 15, "bold"),
                text_color=TEXTO,
                anchor="w",
            ).pack(anchor="w", padx=16, pady=(8, 0))
            ctk.CTkLabel(
                paso,
                text=texto_paso,
                font=crear_fuente("Montserrat", 12),
                text_color="#333333",
                anchor="w",
                justify="left",
                wraplength=760,
            ).pack(anchor="w", padx=16, pady=(0, 8))

        # Botones para ver cómo se ven las alertas
        ejemplos = ctk.CTkFrame(panel, fg_color="transparent")
        ejemplos.pack(side="top", anchor="w", padx=40, pady=(10, 0))
        self.boton_blanco(
            ejemplos,
            "Ver ejemplo de error",
            lambda: self.mostrar_alerta(False, detalle="Este es un ejemplo de cómo se ve un error."),
            170,
        ).pack(side="left", padx=(0, 10))
        self.boton_blanco(
            ejemplos, "Ver ejemplo de éxito", lambda: self.mostrar_alerta(True), 170
        ).pack(side="left")

        self.boton_azul(panel, "Listo", volver).pack(side="bottom", padx=15, pady=(0, 16))