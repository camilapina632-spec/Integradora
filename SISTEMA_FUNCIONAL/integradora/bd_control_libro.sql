-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 08-12-2026 a las 15:00:32
-- Versión del servidor: 10.11.16-MariaDB
-- Versión de PHP: 8.5.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `bd_control_libro`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `alumnos`
--

CREATE TABLE `alumnos` (
  `id` int(11) NOT NULL,
  `nombre` tinytext NOT NULL,
  `apellido_paterno` tinytext NOT NULL,
  `apellido_materno` tinytext DEFAULT NULL,
  `grado` int(2) DEFAULT NULL,
  `grupo` tinytext DEFAULT NULL,
  `turno` enum('MATUTINO','VESPERTINO') DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `alumnos`
--

INSERT INTO `alumnos` (`id`, `nombre`, `apellido_paterno`, `apellido_materno`, `grado`, `grupo`, `turno`) VALUES
(2, 'gAAAAABrFaO1zjBU68tY1xigjeFCiUGpqsI3_NZkeXBjukozBoGfNlo79Ah2LYTjt8FvCP7MNyfuum-XKjGJdX8wWcTETM952A==', 'gAAAAABrFaO1oG67l7SXEAlCsvLHqKtF-9iB2M7FT0rOtq5oULdE8-lBs8b6UVCGe8F2IUDLNo_VVupPpsuJiT67jMC6YbkqaQ==', 'gAAAAABrFaO1dmteeS2zrKhqC3967xPL6lDTfWMAhlR50QJTkqrHDGAN9j1JUIfDLmIM61FqluaiCOO0vbbEw9tx9pj6JSV9Gg==', 3, 'B', 'MATUTINO');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `bibliotecarios`
--

CREATE TABLE `bibliotecarios` (
  `id` int(11) NOT NULL,
  `nombre` tinytext NOT NULL,
  `apellido_paterno` tinytext NOT NULL,
  `apellido_materno` tinytext NOT NULL,
  `turno` enum('MATUTINO','VESPERTINO') DEFAULT NULL,
  `contraseña` varchar(60) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `bibliotecarios`
--

INSERT INTO `bibliotecarios` (`id`, `nombre`, `apellido_paterno`, `apellido_materno`, `turno`, `contraseña`) VALUES
(1, 'gAAAAABrFZc4S9JHKFTc_GbY2Ahs8LYINUnDiP0ke2-5CiujNNWZmttfmtIh4YD5FlGLUTJrPW443tNHS65yxlo7A48vfULoPQ==', 'gAAAAABrFZc4Tw13lSdQn5XX5PLaWaRP16Z5-gaCG0WFdt-phbkCBsoUWsBp0PY3bW78c_zBZ9WHnBJUnvNUg931B_YW7q0-TA==', '', 'MATUTINO', '$2b$12$BDawhuE4COJl9l1by2FgLun5J4vUolihX6sSU8m46LH071swW.VY6'),
(2, 'gAAAAABrFrla7ubv46NdZ0N9uxUUTw0Zxd6GZXRQlB5O4mP_qdkV6M5EGknS0fKn_ifeNGVAQ_FdybA92Sh-ypfiaDfsY2m8eg==', 'gAAAAABrFrlaoD0Tt0GSESLwJGfvxJctdnOFjqbj3Jn2DHAblKQY7gjWAVfMFbkQLuO87lWFtjvgRBZWKXOeZzBDsHCnHtz8XQ==', 'gAAAAABrFrlaZ4BsYDjHoJi_iqe8CS1xWHHKlPaftVHxp-IwWf7bg0fBEV_nHOZiqorL_-OmVucJ-KKHW2UyPlnaUYe1g12Fhg==', 'VESPERTINO', '$2b$12$R9oGh.2zQFlQ0T/VitCnSOroPlM7N7.wjVUsoHSjIP39PDjpdS0lO');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `libros`
--

CREATE TABLE `libros` (
  `ISBN` bigint(20) NOT NULL,
  `titulo` varchar(100) NOT NULL,
  `autor` tinytext NOT NULL,
  `anio_publicacion` year(4) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `libros`
--

INSERT INTO `libros` (`ISBN`, `titulo`, `autor`, `anio_publicacion`) VALUES
(1234567891, 'Ola', 'Camila', '1987'),
(2147483647, 'Cien años de soledad', 'Gabriel Maciaz', '1967');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `prestamos`
--

CREATE TABLE `prestamos` (
  `Id` int(11) NOT NULL,
  `alumno` int(11) NOT NULL,
  `libro` bigint(20) NOT NULL,
  `fecha_prestamo` datetime(6) NOT NULL,
  `fecha_retorno` date DEFAULT NULL,
  `id_bibliotecario` int(11) NOT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `prestamos`
--

INSERT INTO `prestamos` (`Id`, `alumno`, `libro`, `fecha_prestamo`, `fecha_retorno`, `id_bibliotecario`, `activo`) VALUES
(3, 2, 2147483647, '2026-12-06 00:00:00.000000', '2027-12-18', 1, 0);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `alumnos`
--
ALTER TABLE `alumnos`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `bibliotecarios`
--
ALTER TABLE `bibliotecarios`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `libros`
--
ALTER TABLE `libros`
  ADD PRIMARY KEY (`ISBN`);

--
-- Indices de la tabla `prestamos`
--
ALTER TABLE `prestamos`
  ADD PRIMARY KEY (`Id`),
  ADD KEY `fk_prestamos_alumno` (`alumno`),
  ADD KEY `fk_prestamos_bibliotecario` (`id_bibliotecario`),
  ADD KEY `fk_prestamos_libro` (`libro`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `alumnos`
--
ALTER TABLE `alumnos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `bibliotecarios`
--
ALTER TABLE `bibliotecarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `prestamos`
--
ALTER TABLE `prestamos`
  MODIFY `Id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `prestamos`
--
ALTER TABLE `prestamos`
  ADD CONSTRAINT `fk_prestamos_alumno` FOREIGN KEY (`alumno`) REFERENCES `alumnos` (`id`),
  ADD CONSTRAINT `fk_prestamos_bibliotecario` FOREIGN KEY (`id_bibliotecario`) REFERENCES `bibliotecarios` (`id`),
  ADD CONSTRAINT `fk_prestamos_libro` FOREIGN KEY (`libro`) REFERENCES `libros` (`ISBN`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
