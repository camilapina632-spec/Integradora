# ControlLibro

Sistema de escritorio para controlar los libros, alumnos, bibliotecarios y préstamos de una biblioteca escolar. Hecho en Python con CustomTkinter y MySQL/MariaDB.

## Qué hace

- Inicio de sesión para bibliotecarios.
- Agregar, consultar, editar y eliminar libros, alumnos, bibliotecarios y préstamos.
- Buscador en cada lista.
- Préstamos con estado activo o inactivo y filtro por estado.
- Confirmación antes de editar o eliminar.
- Validación de datos en todos los formularios.
- Contraseñas con hash y nombres cifrados en la base de datos.

## Estructura

```
integradora/
├── assets/            # Imágenes
├── controllers/       # Validaciones y lógica
├── models/            # Consultas a la base de datos
├── views/             # Pantallas
├── conexionBD.py      # Conexión a la base de datos
└── seguridad.py       # Cifrado y contraseñas
```

## Instalación

1. Instala Python 3 y ten MySQL o MariaDB en ejecución.
2. Instala las dependencias:

   ```bash
   pip install customtkinter pillow mysql-connector-python bcrypt
   ```

3. Crea la base de datos `bd_controllibro` con sus tablas: `libros`, `alumnos`, `bibliotecarios` y `prestamos`.
4. Escribe los datos de tu servidor en `conexionBD.py`.
5. Ejecuta el programa:

   ```bash
   python main.py
   ```

## Primer inicio de sesión

Si no hay bibliotecarios, el sistema crea uno automáticamente:

- Usuario: `Usuario1`
- Contraseña: `1234` o `MiClave123`

Cámbiala después de entrar.

## Reglas importantes

- El ISBN de un libro no se puede modificar.
- No se puede eliminar un libro, alumno o bibliotecario con préstamos asociados.
- No se puede eliminar al bibliotecario con la sesión activa.
- Las fechas van en formato `DD/MM/AAAA`.