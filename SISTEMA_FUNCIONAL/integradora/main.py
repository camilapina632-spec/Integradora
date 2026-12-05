import customtkinter as ctk
from controllers.CL_controllers import ControlLibroController
from views.CL_views import ControlLibroView


def main():
    # Modo claro para toda la aplicación
    ctk.set_appearance_mode("light")

    # Ventana principal
    ventana = ctk.CTk()

    # Creamos la vista y el controlador, y los conectamos entre sí
    vista = ControlLibroView(ventana)
    controlador = ControlLibroController(vista)
    vista.enlazar_controlador(controlador)
    
    def al_cerrar():
        ControlLibroController.cerrar_aplicacion(ventana)

    ventana.protocol("WM_DELETE_WINDOW", al_cerrar)
    controlador.iniciar()
    ventana.mainloop()


if __name__ == "__main__":
    main()