-- ==============================================================================
-- Script SQL para crear la base de datos de Inventario
-- Sistema: MySQL
-- Estructura actualizada según la tabla del usuario
-- ==============================================================================

-- Crear la base de datos
CREATE DATABASE IF NOT EXISTS inventario;

-- Usar la base de datos
USE inventario;

-- Crear tabla de usuarios (estructura actualizada)
CREATE TABLE IF NOT EXISTS usuarios (
    Id_usuarios INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    apellido VARCHAR(50) NOT NULL,
    usuario VARCHAR(80) NOT NULL UNIQUE,
    clave VARCHAR(100) NOT NULL,
    rol ENUM('cliente', 'administrador', 'empleado') DEFAULT 'empleado' NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_usuario (usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Insertar usuarios de prueba
INSERT INTO usuarios (nombre, apellido, usuario, clave, rol) VALUES
('Juan', 'Pérez', 'admin', '1234', 'administrador'),
('María', 'González', 'usuario', '1234', 'empleado'),
('Pedro', 'Ramírez', 'invitado', '0000', 'cliente'),
('Ana', 'López', 'empleado1', '1234', 'empleado');

-- Verificar datos insertados
SELECT Id_usuarios, nombre, apellido, usuario, rol, fecha_creacion FROM usuarios;

-- ==============================================================================
-- COMANDOS ÚTILES PARA GESTIÓN DE USUARIOS
-- ==============================================================================

-- Ver todos los usuarios (sin mostrar contraseñas)
-- SELECT Id_usuarios, nombre, apellido, usuario, rol FROM usuarios;

-- Buscar un usuario específico
-- SELECT * FROM usuarios WHERE usuario = 'admin';

-- Agregar un nuevo usuario
-- INSERT INTO usuarios (nombre, apellido, usuario, clave, rol) 
-- VALUES ('Carlos', 'Martínez', 'carlos', '1234', 'empleado');

-- Cambiar contraseña de un usuario
-- UPDATE usuarios SET clave = 'nueva_clave' WHERE usuario = 'admin';

-- Cambiar rol de un usuario
-- UPDATE usuarios SET rol = 'administrador' WHERE usuario = 'empleado1';

-- Actualizar nombre y apellido
-- UPDATE usuarios SET nombre = 'Nuevo Nombre', apellido = 'Nuevo Apellido' WHERE usuario = 'admin';

-- Eliminar un usuario
-- DELETE FROM usuarios WHERE usuario = 'invitado';

-- Contar usuarios por rol
-- SELECT rol, COUNT(*) as total FROM usuarios GROUP BY rol;

-- Buscar usuarios por rol
-- SELECT nombre, apellido, usuario FROM usuarios WHERE rol = 'administrador';

-- ==============================================================================
-- VERIFICACIÓN DE LA ESTRUCTURA
-- ==============================================================================

-- Ver la estructura de la tabla
-- DESCRIBE usuarios;

-- Ver los roles disponibles
-- SHOW COLUMNS FROM usuarios LIKE 'rol';

-- ==============================================================================
-- NOTAS IMPORTANTES
-- ==============================================================================

/*
1. SEGURIDAD EN PRODUCCIÓN:
   - NUNCA almacenes contraseñas en texto plano
   - Usa funciones de hash como SHA2, bcrypt o password_hash
   - Ejemplo: UPDATE usuarios SET clave = SHA2('contraseña', 256) WHERE usuario = 'admin';

2. CONFIGURACIÓN DE LA APLICACIÓN:
   - El archivo login.py está configurado con USAR_BASE_DE_DATOS = True
   - Si hay problemas de conexión, cambia a False para usar modo local

3. CREDENCIALES DE CONEXIÓN:
   - Host: localhost
   - Usuario: root
   - Contraseña: (vacía por defecto)
   - Base de datos: inventario
   
   Para cambiar estos valores, edita el diccionario bd_config en sesion.py

4. USUARIOS DE PRUEBA CREADOS:
   - admin / 1234 (administrador)
   - usuario / 1234 (empleado)
   - invitado / 0000 (cliente)
   - empleado1 / 1234 (empleado)

5. IMPORTAR ESTE SCRIPT:
   Desde terminal:
   mysql -u root -p < crear_bd_usuarios.sql
   
   Desde phpMyAdmin:
   Importar > Seleccionar archivo > Ejecutar

6. ROLES DISPONIBLES:
   - cliente: Usuario con acceso limitado
   - empleado: Usuario estándar (por defecto)
   - administrador: Usuario con todos los permisos

7. VALIDACIÓN DE CAMPOS:
   - nombre: máximo 50 caracteres
   - apellido: máximo 50 caracteres
   - usuario: máximo 80 caracteres (único)
   - clave: máximo 100 caracteres
*/

-- ==============================================================================
-- FIN DEL SCRIPT
-- ==============================================================================

-- ==============================================================================
-- COMANDOS ÚTILES
-- ==============================================================================

-- Ver todos los usuarios
-- SELECT usuario, nombre_completo, rol, activo FROM usuarios;

-- Agregar un nuevo usuario
-- INSERT INTO usuarios (usuario, clave, nombre_completo, rol) 
-- VALUES ('nuevo_usuario', 'contraseña123', 'Nombre Completo', 'usuario');

-- Cambiar contraseña
-- UPDATE usuarios SET clave = 'nueva_contraseña' WHERE usuario = 'admin';

-- Desactivar un usuario
-- UPDATE usuarios SET activo = 0 WHERE usuario = 'invitado';

-- Activar un usuario
-- UPDATE usuarios SET activo = 1 WHERE usuario = 'invitado';

-- Eliminar un usuario
-- DELETE FROM usuarios WHERE usuario = 'nombre_usuario';

-- Actualizar último acceso (esto lo haría automáticamente la aplicación)
-- UPDATE usuarios SET ultimo_acceso = CURRENT_TIMESTAMP WHERE usuario = 'admin';

-- ==============================================================================
-- NOTAS IMPORTANTES
-- ==============================================================================

/*
1. En producción, NUNCA almacenes contraseñas en texto plano
   - Usa funciones de hash como SHA256, bcrypt o password_hash de PHP
   - Ejemplo: INSERT INTO usuarios VALUES (1, 'admin', SHA2('1234', 256), ...)

2. Para activar el modo MySQL en la aplicación:
   - Abre el archivo login.py
   - Cambia: USAR_BASE_DE_DATOS = True

3. Configuración de conexión en sesion.py:
   - Host: localhost
   - Usuario: root
   - Contraseña: (vacía por defecto)
   - Base de datos: inventario
   
4. Si usas otro host o credenciales, edita el diccionario bd_config en sesion.py

5. Para importar este script en MySQL:
   mysql -u root -p < crear_bd_usuarios.sql
   
   O desde phpMyAdmin:
   - Importar > Seleccionar archivo > Ejecutar
*/

-- ==============================================================================
-- FIN DEL SCRIPT
-- ==============================================================================
