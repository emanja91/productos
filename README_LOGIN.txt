================================================================================
           SISTEMA DE LOGIN - INVENTARIO DE ARTÍCULOS
================================================================================

📋 DESCRIPCIÓN
--------------
Sistema de autenticación para el Sistema de Gestión de Inventario.
Permite ingresar con credenciales y acceder al formulario de artículos.


🚀 CÓMO EJECUTAR EL SISTEMA
---------------------------
1. Asegúrate de tener todos los archivos en la carpeta Productos:
   - login.py (Formulario de login)
   - sesion.py (Lógica de autenticación)
   - formulario_articulos.py (Sistema principal)
   - Articulos.py (Modelo de datos)

2. Ejecuta el archivo login.py:
   python login.py


🔑 CREDENCIALES POR DEFECTO
---------------------------
El sistema tiene dos modos de operación:

MODO 1: Sin Base de Datos (Por defecto - RECOMENDADO)
------------------------------------------------------
Usuario: admin      | Contraseña: 1234
Usuario: usuario    | Contraseña: 1234
Usuario: invitado   | Contraseña: 0000

MODO 2: Con Base de Datos MySQL
--------------------------------
Requiere tener instalado MySQL con una base de datos "inventario"
y una tabla "usuarios" con los campos: usuario, clave


⚙️ CONFIGURACIÓN
----------------
Para cambiar entre modos, edita el archivo login.py:

Busca la línea:
    USAR_BASE_DE_DATOS = False

- False = Usa credenciales locales (no requiere MySQL)
- True  = Usa base de datos MySQL


📁 ESTRUCTURA DE ARCHIVOS
-------------------------
login.py
├── Importa → sesion.py (Sistema de autenticación)
└── Abre  → formulario_articulos.py (Sistema principal)


🔧 FUNCIONALIDADES
------------------
✓ Validación de credenciales
✓ Interfaz moderna y profesional
✓ Manejo de errores
✓ Soporte para MySQL o credenciales locales
✓ Acceso directo al sistema de inventario tras login exitoso


💡 NOTAS IMPORTANTES
--------------------
1. El modo sin base de datos es ideal para aprender y practicar
2. No necesitas instalar MySQL para usar el sistema básico
3. Las credenciales se validan en tiempo real
4. La ventana de login se cierra automáticamente tras login exitoso
5. El sistema principal se abre en una nueva ventana


🐛 SOLUCIÓN DE PROBLEMAS
------------------------
Problema: "No se pudo abrir el sistema"
Solución: Verifica que formulario_articulos.py esté en la misma carpeta

Problema: Error de conexión MySQL
Solución: Cambia USAR_BASE_DE_DATOS = False en login.py

Problema: "Campos vacíos"
Solución: Ingresa usuario y contraseña antes de hacer clic en Iniciar Sesión


📚 APRENDIZAJE - CONCEPTOS UTILIZADOS
--------------------------------------
- Programación Orientada a Objetos (POO)
- Tkinter para interfaces gráficas
- Manejo de módulos en Python
- Validación de formularios
- Conexión a base de datos (opcional)
- Manejo de excepciones


================================================================================
Autor: Eduardo Manjarres
Fecha: Febrero 2026
Versión: 1.0
================================================================================
