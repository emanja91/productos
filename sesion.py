# ==============================================================================
# Módulo de Sesión - Gestión de Login y Autenticación
# ==============================================================================

import mysql.connector
from mysql.connector import Error


class SistemaAutenticacion:
    """Clase para manejar la autenticación de usuarios"""
    
    def __init__(self, usar_bd=True):
        """
        Inicializa el sistema de autenticación
        
        Args:
            usar_bd (bool): True para usar MySQL, False para usar credenciales hardcodeadas
        """
        self.usar_bd = usar_bd
        self.usuario_actual = None
        self.datos_usuario = {}  # Almacena información adicional del usuario
        self.clave_actual = None  # Almacena la clave actual para validaciones
        
        # Claves por defecto que indican primer ingreso
        self.claves_por_defecto = ["1234", "0000", "admin", "password", "123456"]
        
        # Credenciales por defecto (cuando no se usa BD)
        self.usuarios_default = {
            "admin": {
                "clave": "1234",
                "nombre": "Administrador",
                "apellido": "del Sistema",
                "rol": "administrador"
            },
            "usuario": {
                "clave": "1234",
                "nombre": "Usuario",
                "apellido": "Regular",
                "rol": "empleado"
            },
            "invitado": {
                "clave": "0000",
                "nombre": "Usuario",
                "apellido": "Invitado",
                "rol": "cliente"
            }
        }
        
        # Configuración de base de datos
        self.bd_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'inventario'
        }
    
    def verificar_credenciales(self, usuario, clave):
        """
        Verifica si las credenciales son correctas
        
        Args:
            usuario (str): Nombre de usuario
            clave (str): Contraseña
            
        Returns:
            tuple: (bool, str) - (resultado, mensaje)
        """
        if self.usar_bd:
            return self._verificar_con_bd(usuario, clave)
        else:
            return self._verificar_sin_bd(usuario, clave)
    
    def _verificar_sin_bd(self, usuario, clave):
        """
        Verifica credenciales con el diccionario local
        
        Args:
            usuario (str): Nombre de usuario
            clave (str): Contraseña
            
        Returns:
            tuple: (bool, str) - (resultado, mensaje)
        """
        if usuario in self.usuarios_default:
            datos = self.usuarios_default[usuario]
            if datos["clave"] == clave:
                self.usuario_actual = usuario
                self.clave_actual = clave  # Guardar clave actual
                # Guardar información del usuario (similar a BD)
                self.datos_usuario = {
                    'id': 0,  # No hay ID en modo local
                    'nombre': datos["nombre"],
                    'apellido': datos["apellido"],
                    'usuario': usuario,
                    'rol': datos["rol"]
                }
                
                # Mensaje personalizado con nombre completo
                nombre_completo = f"{datos['nombre']} {datos['apellido']}"
                mensaje = f"Bienvenido, {nombre_completo}!\nRol: {datos['rol'].capitalize()}"
                return (True, mensaje)
            else:
                return (False, "Contraseña incorrecta")
        else:
            return (False, "Usuario no encontrado")
    
    def _verificar_con_bd(self, usuario, clave):
        """
        Verifica credenciales consultando la base de datos MySQL
        Estructura de tabla esperada:
        - Id_usuarios (int, primary key)
        - nombre (varchar)
        - apellido (varchar)
        - usuario (varchar)
        - clave (varchar)
        - rol (enum: 'cliente', 'administrador', 'empleado')
        
        Args:
            usuario (str): Nombre de usuario
            clave (str): Contraseña
            
        Returns:
            tuple: (bool, str) - (resultado, mensaje)
        """
        conexion = None
        try:
            # Conectar a la base de datos
            conexion = mysql.connector.connect(**self.bd_config)
            cursor = conexion.cursor()
            
            # Consulta parametrizada para evitar SQL Injection
            # Selecciona todos los campos de la tabla usuarios
            sql = "SELECT Id_usuarios, nombre, apellido, usuario, rol FROM usuarios WHERE usuario = %s AND clave = %s"
            cursor.execute(sql, (usuario, clave))
            resultado = cursor.fetchone()
            
            # Verificar resultado
            if resultado:
                # Guardar información del usuario
                self.usuario_actual = usuario
                self.clave_actual = clave  # Guardar clave actual
                self.datos_usuario = {
                    'id': resultado[0],
                    'nombre': resultado[1],
                    'apellido': resultado[2],
                    'usuario': resultado[3],
                    'rol': resultado[4]
                }
                
                # Mensaje personalizado con nombre completo
                nombre_completo = f"{resultado[1]} {resultado[2]}"
                mensaje = f"Bienvenido, {nombre_completo}!\nRol: {resultado[4].capitalize()}"
                return (True, mensaje)
            else:
                return (False, "Usuario o contraseña incorrectos")
                
        except Error as e:
            error_msg = str(e)
            # Mensaje de error más específico
            if "Access denied" in error_msg:
                return (False, "Error: Credenciales de base de datos incorrectas")
            elif "Unknown database" in error_msg:
                return (False, "Error: Base de datos 'inventario' no existe")
            elif "Table" in error_msg and "doesn't exist" in error_msg:
                return (False, "Error: Tabla 'usuarios' no existe")
            else:
                return (False, f"Error de conexión a BD: {error_msg}")
        
        finally:
            # Cerrar conexión
            if conexion is not None and conexion.is_connected():
                cursor.close()
                conexion.close()
    
    def cerrar_sesion(self):
        """Cierra la sesión actual"""
        self.usuario_actual = None
        self.datos_usuario = {}
        self.clave_actual = None
    
    def obtener_usuario_actual(self):
        """Retorna el nombre del usuario actual"""
        return self.usuario_actual
    
    def obtener_datos_usuario(self):
        """Retorna toda la información del usuario actual"""
        return self.datos_usuario
    
    def obtener_rol_usuario(self):
        """Retorna el rol del usuario actual"""
        return self.datos_usuario.get('rol', None)
    
    def obtener_nombre_completo(self):
        """Retorna el nombre completo del usuario actual"""
        if self.datos_usuario:
            return f"{self.datos_usuario.get('nombre', '')} {self.datos_usuario.get('apellido', '')}"
        return self.usuario_actual
    
    def es_primer_ingreso(self):
        """
        Verifica si el usuario está usando una contraseña por defecto (primer ingreso)
        
        Returns:
            bool: True si es primer ingreso (clave por defecto)
        """
        if self.clave_actual in self.claves_por_defecto:
            return True
        return False
    
    def cambiar_clave(self, clave_actual, clave_nueva):
        """
        Cambia la contraseña del usuario actual
        
        Args:
            clave_actual (str): Contraseña actual (para verificar)
            clave_nueva (str): Nueva contraseña
        
        Returns:
            tuple: (bool, str) - (éxito, mensaje)
        """
        if not self.usuario_actual:
            return (False, "No hay usuario en sesión")
        
        # Verificar que la clave actual sea correcta
        if clave_actual != self.clave_actual:
            return (False, "La contraseña actual es incorrecta")
        
        # Cambiar según el modo
        if self.usar_bd:
            return self._cambiar_clave_bd(clave_nueva)
        else:
            return self._cambiar_clave_local(clave_nueva)
    
    def _cambiar_clave_local(self, clave_nueva):
        """
        Cambia la clave en modo local
        
        Args:
            clave_nueva (str): Nueva contraseña
        
        Returns:
            tuple: (bool, str)
        """
        if self.usuario_actual in self.usuarios_default:
            self.usuarios_default[self.usuario_actual]["clave"] = clave_nueva
            self.clave_actual = clave_nueva
            return (True, "Contraseña cambiada exitosamente")
        return (False, "Error al cambiar la contraseña")
    
    def _cambiar_clave_bd(self, clave_nueva):
        """
        Cambia la clave en la base de datos MySQL
        
        Args:
            clave_nueva (str): Nueva contraseña
        
        Returns:
            tuple: (bool, str)
        """
        conexion = None
        try:
            # Conectar a la base de datos
            conexion = mysql.connector.connect(**self.bd_config)
            cursor = conexion.cursor()
            
            # Actualizar la contraseña
            sql = "UPDATE usuarios SET clave = %s WHERE usuario = %s"
            cursor.execute(sql, (clave_nueva, self.usuario_actual))
            conexion.commit()
            
            # Verificar que se actualizó
            if cursor.rowcount > 0:
                self.clave_actual = clave_nueva
                return (True, "Contraseña cambiada exitosamente")
            else:
                return (False, "No se pudo actualizar la contraseña")
            
        except Error as e:
            return (False, f"Error al cambiar contraseña: {str(e)}")
        
        finally:
            # Cerrar conexión
            if conexion is not None and conexion.is_connected():
                cursor.close()
                conexion.close()
    
    def cambiar_modo_bd(self, usar_bd):
        """
        Cambia entre modo BD y modo local
        
        Args:
            usar_bd (bool): True para MySQL, False para local
        """
        self.usar_bd = usar_bd


# ==============================================================================
# FUNCIONES DE UTILIDAD
# ==============================================================================

def validar_credenciales_simples(usuario, clave):
    """
    Función simple para validar credenciales (sin clase)
    Útil para usar directamente en el login
    
    Args:
        usuario (str): Nombre de usuario
        clave (str): Contraseña
        
    Returns:
        bool: True si las credenciales son correctas
    """
    usuarios_validos = {
        "admin": "1234",
        "usuario": "1234",
        "invitado": "0000"
    }
    
    return usuario in usuarios_validos and usuarios_validos[usuario] == clave