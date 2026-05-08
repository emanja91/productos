# ==============================================================================
# Script de Diagnóstico - Conexión MySQL
# ==============================================================================

import mysql.connector
from mysql.connector import Error

print("="*70)
print("           DIAGNÓSTICO DE CONEXIÓN MYSQL")
print("="*70)

# Configuración (la misma que en sesion.py)
config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'inventario'
}

print("\n[1] PROBANDO CONEXIÓN A MYSQL...")
print(f"    Host: {config['host']}")
print(f"    Usuario: {config['user']}")
print(f"    Base de datos: {config['database']}")

try:
    # Intentar conectar
    conexion = mysql.connector.connect(**config)
    
    if conexion.is_connected():
        print("\n    ✅ CONEXIÓN EXITOSA!")
        
        db_info = conexion.get_server_info()
        print(f"    Versión de MySQL: {db_info}")
        
        cursor = conexion.cursor()
        
        # Verificar la base de datos
        cursor.execute("SELECT DATABASE();")
        bd_actual = cursor.fetchone()
        print(f"    Base de datos actual: {bd_actual[0]}")
        
        # Verificar si existe la tabla usuarios
        print("\n[2] VERIFICANDO TABLA 'usuarios'...")
        cursor.execute("SHOW TABLES LIKE 'usuarios'")
        tabla_existe = cursor.fetchone()
        
        if tabla_existe:
            print("    ✅ Tabla 'usuarios' encontrada!")
            
            # Mostrar estructura de la tabla
            print("\n[3] ESTRUCTURA DE LA TABLA:")
            cursor.execute("DESCRIBE usuarios")
            columnas = cursor.fetchall()
            
            print(f"\n    {'Campo':<15} {'Tipo':<20} {'Null':<8} {'Key':<8} {'Default':<10}")
            print("    " + "-"*70)
            for columna in columnas:
                print(f"    {columna[0]:<15} {columna[1]:<20} {columna[2]:<8} {columna[3]:<8} {str(columna[4]):<10}")
            
            # Contar usuarios
            print("\n[4] USUARIOS EN LA BASE DE DATOS:")
            cursor.execute("SELECT COUNT(*) FROM usuarios")
            total = cursor.fetchone()[0]
            print(f"    Total de usuarios: {total}")
            
            # Mostrar usuarios (sin contraseñas)
            if total > 0:
                cursor.execute("SELECT Id_usuarios, nombre, apellido, usuario, rol FROM usuarios")
                usuarios = cursor.fetchall()
                
                print(f"\n    {'ID':<5} {'Nombre':<15} {'Apellido':<15} {'Usuario':<15} {'Rol':<15}")
                print("    " + "-"*70)
                for usr in usuarios:
                    print(f"    {usr[0]:<5} {usr[1]:<15} {usr[2]:<15} {usr[3]:<15} {usr[4]:<15}")
                
                # Probar login con un usuario de prueba
                print("\n[5] PROBANDO LOGIN...")
                print("    Intentando: usuario='admin', clave='1234'")
                
                sql = "SELECT Id_usuarios, nombre, apellido, usuario, rol FROM usuarios WHERE usuario = %s AND clave = %s"
                cursor.execute(sql, ('admin', '1234'))
                resultado = cursor.fetchone()
                
                if resultado:
                    print(f"    ✅ LOGIN EXITOSO!")
                    print(f"    Bienvenido: {resultado[1]} {resultado[2]}")
                    print(f"    Rol: {resultado[4]}")
                else:
                    print(f"    ❌ LOGIN FALLIDO")
                    print(f"    No se encontró el usuario 'admin' con clave '1234'")
                    print(f"    Verifica que el usuario exista en la tabla")
            else:
                print("\n    ⚠️  No hay usuarios en la tabla")
                print("    Ejecuta el script crear_bd_usuarios.sql para crear usuarios de prueba")
        else:
            print("    ❌ Tabla 'usuarios' NO existe!")
            print("\n    SOLUCIÓN:")
            print("    1. Ejecuta el script: crear_bd_usuarios.sql")
            print("    2. O ejecuta estos comandos en MySQL:")
            print("""
    CREATE TABLE usuarios (
        Id_usuarios INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(50) NOT NULL,
        apellido VARCHAR(50) NOT NULL,
        usuario VARCHAR(80) NOT NULL UNIQUE,
        clave VARCHAR(100) NOT NULL,
        rol ENUM('cliente', 'administrador', 'empleado') DEFAULT 'empleado' NOT NULL
    );
    
    INSERT INTO usuarios (nombre, apellido, usuario, clave, rol) VALUES
    ('Juan', 'Pérez', 'admin', '1234', 'administrador');
            """)

except Error as e:
    print(f"\n    ❌ ERROR DE CONEXIÓN!")
    print(f"    {str(e)}")
    
    print("\n    POSIBLES SOLUCIONES:")
    if "Access denied" in str(e):
        print("    1. Verifica el usuario y contraseña de MySQL")
        print("    2. Edita config en sesion.py si usas otras credenciales")
    elif "Unknown database" in str(e):
        print("    1. La base de datos 'inventario' no existe")
        print("    2. Créala ejecutando: CREATE DATABASE inventario;")
        print("    3. O ejecuta el script: crear_bd_usuarios.sql")
    elif "Can't connect" in str(e):
        print("    1. Asegúrate de que MySQL esté corriendo")
        print("    2. Verifica que el servidor esté en 'localhost'")
        print("    3. Inicia MySQL desde XAMPP, WAMP o el servicio de Windows")
    else:
        print("    1. Verifica que MySQL esté instalado y corriendo")
        print("    2. Revisa la configuración en sesion.py")

finally:
    # Cerrar conexión
    if 'conexion' in locals() and conexion.is_connected():
        cursor.close()
        conexion.close()
        print("\n[✓] Conexión cerrada correctamente")

print("\n" + "="*70)
print("           FIN DEL DIAGNÓSTICO")
print("="*70)

print("\n💡 RECOMENDACIONES:")
print("   - Si todo está OK, ejecuta: python login.py")
print("   - Si hay errores, sigue las soluciones sugeridas arriba")
print("   - Si no tienes MySQL, cambia USAR_BASE_DE_DATOS = False en login.py")

input("\nPresiona Enter para salir...")
