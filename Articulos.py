import mysql.connector
import os

class Articulos:
    def abrir(self):
        conexion = mysql.connector.connect(host="localhost", user="root", passwd="", database="inventario")
        return conexion
    
    def verificar_tabla_imagen(self):
        """Verifica si la columna imagen existe, si no la crea"""
        try:
            conexion = self.abrir()
            cursor = conexion.cursor()
            # Verificar si la columna imagen existe
            cursor.execute("SHOW COLUMNS FROM articulos LIKE 'imagen'")
            resultado = cursor.fetchone()
            
            if not resultado:
                # Agregar columna imagen si no existe
                cursor.execute("ALTER TABLE articulos ADD COLUMN imagen VARCHAR(500) DEFAULT NULL")
                conexion.commit()
            
            conexion.close()
        except Exception as e:
            print(f"Error al verificar/crear columna imagen: {e}")
    
    # insertar articulos en la tabla de la base de datos
    def alta(self, datos):
        self.verificar_tabla_imagen()
        conexion = self.abrir()
        cursor = conexion.cursor()
        sql = "INSERT INTO articulos (descripcion, precio, imagen) VALUES (%s, %s, %s)"
        cursor.execute(sql, datos)
        conexion.commit()
        conexion.close()
    
    def consulta(self, datos):
        self.verificar_tabla_imagen()
        conexion = self.abrir()
        cursor = conexion.cursor()
        sql = "SELECT id, descripcion, precio, imagen FROM articulos WHERE id = %s"
        cursor.execute(sql, datos)
        resultado = cursor.fetchall()
        conexion.close()
        return resultado
    
    def modificar(self, datos):
        """Modifica un artículo existente"""
        self.verificar_tabla_imagen()
        conexion = self.abrir()
        cursor = conexion.cursor()
        sql = "UPDATE articulos SET descripcion = %s, precio = %s, imagen = %s WHERE id = %s"
        cursor.execute(sql, datos)
        conexion.commit()
        conexion.close()
    
    def recuperar_todos(self):
        self.verificar_tabla_imagen()
        conexion = self.abrir()
        cursor = conexion.cursor()
        sql = "SELECT id, descripcion, precio, imagen FROM articulos"
        cursor.execute(sql)
        resultado = cursor.fetchall()
        conexion.close()
        return resultado
