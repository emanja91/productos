import tkinter as tk
from tkinter import ttk
from tkinter import messagebox as mb
from tkinter import filedialog
import Articulos as articulos
from datetime import datetime
import random
import os
import subprocess
from PIL import Image, ImageTk
import shutil
import tempfile
import time

def formatear_precio_cop(valor):
    """
    Formatea un precio en pesos colombianos (COP)
    Formato: $25.000 o $1.234.567 (punto para miles)
    Solo muestra decimales si son diferentes de cero: $25.500,50
    """
    try:
        numero = float(valor)
        
        # Verificar si tiene decimales significativos
        parte_entera = int(numero)
        parte_decimal = numero - parte_entera
        
        # Formatear parte entera con puntos para miles
        parte_entera_formateada = f"{parte_entera:,}".replace(',', '.')
        
        # Solo agregar decimales si son diferentes de cero
        if parte_decimal > 0:
            # Formatear decimales con 2 dígitos
            decimales = f"{parte_decimal:.2f}".split('.')[1]
            return f"${parte_entera_formateada},{decimales}"
        else:
            return f"${parte_entera_formateada}"
    except:
        return "$0"

class DialogoPersonalizado:
    """Clase para crear diálogos personalizados con mejor estética"""
    
    @staticmethod
    def mostrar(tipo, titulo, mensaje, parent=None, imagen_path=None):
        """
        Muestra un diálogo personalizado
        tipo: 'exito', 'error', 'advertencia', 'info'
        imagen_path: ruta opcional de imagen para mostrar junto al icono
        """
        # Ajustar tamaño si hay imagen
        ancho = 550 if imagen_path else 450
        alto = 380 if imagen_path else 300
        
        ventana = tk.Toplevel(parent)
        ventana.title(titulo)
        ventana.geometry(f"{ancho}x{alto}")
        ventana.resizable(False, False)
        ventana.configure(bg="white")
        
        # Centrar la ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (ancho // 2)
        y = (ventana.winfo_screenheight() // 2) - (alto // 2)
        ventana.geometry(f'{ancho}x{alto}+{x}+{y}')
        
        # Configuración según tipo
        configs = {
            'exito': {
                'color': '#27AE60',
                'icono': '✓',
                'icono_bg': '#D5F4E6'
            },
            'error': {
                'color': '#E74C3C',
                'icono': '✗',
                'icono_bg': '#FADBD8'
            },
            'advertencia': {
                'color': '#F39C12',
                'icono': '⚠',
                'icono_bg': '#FCF3CF'
            },
            'info': {
                'color': '#3498DB',
                'icono': 'ℹ',
                'icono_bg': '#D6EAF8'
            }
        }
        
        config = configs.get(tipo, configs['info'])
        
        # Barra superior de color
        barra_superior = tk.Frame(ventana, bg=config['color'], height=8)
        barra_superior.pack(fill=tk.X)
        
        # Frame principal para iconos (horizontal si hay imagen)
        if imagen_path:
            frame_contenido_visual = tk.Frame(ventana, bg="white")
            frame_contenido_visual.pack(pady=15)
            
            # Frame para el icono (izquierda)
            frame_icono = tk.Frame(frame_contenido_visual, bg=config['icono_bg'])
            frame_icono.pack(side=tk.LEFT, padx=(20, 10))
            
            label_icono = tk.Label(
                frame_icono,
                text=config['icono'],
                font=("Segoe UI", 40, "bold"),
                bg=config['icono_bg'],
                fg=config['color'],
                width=2,
                height=1
            )
            label_icono.pack(padx=15, pady=12)
            
            # Frame para la imagen del artículo (derecha)
            try:
                if os.path.exists(imagen_path):
                    frame_imagen = tk.Frame(frame_contenido_visual, bg="white", relief=tk.RIDGE, bd=2)
                    frame_imagen.pack(side=tk.LEFT, padx=(10, 20))
                    
                    # Cargar y redimensionar imagen
                    img = Image.open(imagen_path)
                    img.thumbnail((120, 120), Image.Resampling.LANCZOS)
                    
                    # Guardar referencia de imagen en la ventana
                    ventana.imagen_preview = ImageTk.PhotoImage(img)
                    
                    label_imagen = tk.Label(
                        frame_imagen,
                        image=ventana.imagen_preview,
                        bg="white"
                    )
                    label_imagen.pack(padx=3, pady=3)
                    
                    # Label descriptivo bajo la imagen
                    tk.Label(
                        frame_contenido_visual,
                        text="",
                        font=("Segoe UI", 7),
                        bg="white",
                        fg="#7F8C8D"
                    ).pack()
            except Exception as e:
                print(f"Error al cargar imagen en diálogo: {e}")
        else:
            # Frame para el icono normal (sin imagen)
            frame_icono = tk.Frame(ventana, bg=config['icono_bg'])
            frame_icono.pack(pady=20)
            
            label_icono = tk.Label(
                frame_icono,
                text=config['icono'],
                font=("Segoe UI", 50, "bold"),
                bg=config['icono_bg'],
                fg=config['color'],
                width=2,
                height=1
            )
            label_icono.pack(padx=20, pady=15)
        
        # Título del mensaje
        label_titulo = tk.Label(
            ventana,
            text=titulo,
            font=("Segoe UI", 14, "bold"),
            bg="white",
            fg="#2C3E50"
        )
        label_titulo.pack(pady=(10, 5))
        
        # Mensaje
        wrap_width = 480 if imagen_path else 380
        label_mensaje = tk.Label(
            ventana,
            text=mensaje,
            font=("Segoe UI", 10),
            bg="white",
            fg="#5D6D7E",
            wraplength=wrap_width,
            justify=tk.CENTER
        )
        label_mensaje.pack(pady=(0, 20))
        
        # Botón Aceptar
        btn_aceptar = tk.Button(
            ventana,
            text="Aceptar",
            font=("Segoe UI", 11, "bold"),
            bg=config['color'],
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=ventana.destroy,
            activebackground=config['color'],
            activeforeground="white"
        )
        btn_aceptar.pack(pady=(0, 20), ipadx=40, ipady=10)
        
        # Efectos hover
        def on_enter(e):
            e.widget.config(bg=DialogoPersonalizado._oscurecer_color(config['color']))
        
        def on_leave(e):
            e.widget.config(bg=config['color'])
        
        btn_aceptar.bind("<Enter>", on_enter)
        btn_aceptar.bind("<Leave>", on_leave)
        
        # Bind Escape y Enter para cerrar
        ventana.bind('<Escape>', lambda e: ventana.destroy())
        ventana.bind('<Return>', lambda e: ventana.destroy())
        
        # Hacer modal
        ventana.transient(parent)
        ventana.grab_set()
        
        # Enfocar el botón
        btn_aceptar.focus_set()
        
        ventana.wait_window()
    
    @staticmethod
    def _oscurecer_color(color_hex):
        """Oscurece un color hexadecimal para efecto hover"""
        colores_oscuros = {
            '#27AE60': '#229954',
            '#E74C3C': '#C0392B',
            '#F39C12': '#D68910',
            '#3498DB': '#2980B9'
        }
        return colores_oscuros.get(color_hex, color_hex)

class DashboardArticulos:
    def __init__(self, nombre_usuario="Usuario", rol_usuario="Empleado", sistema_auth=None, primer_ingreso=False):
        """
        Inicializa el dashboard del sistema de inventario
        
        Args:
            nombre_usuario (str): Nombre completo del usuario que hizo login
            rol_usuario (str): Rol del usuario (cliente, administrador, empleado)
            sistema_auth: Instancia del sistema de autenticación
            primer_ingreso (bool): True si es el primer ingreso del usuario
        """
        self.articulo1 = articulos.Articulos()
        
        # Datos del usuario que hizo login
        self.nombre_usuario = nombre_usuario
        self.rol_usuario = rol_usuario
        self.sistema_auth = sistema_auth
        self.primer_ingreso = primer_ingreso
        
        # ========== CONFIGURACIÓN DE TIMEOUT DE SEGURIDAD ==========
        self.TIEMPO_TIMEOUT = 300  # 5 minutos en segundos (300)
        self.TIEMPO_ADVERTENCIA = 30  # Advertir 30 segundos antes
        self.ultima_actividad = time.time()
        self.timer_timeout = None
        self.ventana_advertencia_mostrada = False
        # ==========================================================
        
        # Configuración de la ventana principal
        self.ventana = tk.Tk()
        self.ventana.title("Sistema de Gestión de Inventario")
        self.ventana.geometry("1200x700")
        self.ventana.state('zoomed')  # Inicia maximizada
        
        # Paleta de colores moderna
        self.color_primario = "#2C3E50"      # Azul oscuro
        self.color_secundario = "#3498DB"    # Azul
        self.color_acento = "#E74C3C"        # Rojo
        self.color_exito = "#27AE60"         # Verde
        self.color_warning = "#F39C12"       # Naranja
        self.color_fondo = "#ECF0F1"         # Gris claro
        self.color_card = "#FFFFFF"          # Blanco
        self.color_texto = "#2C3E50"
        self.color_sidebar = "#34495E"       # Gris azulado
        
        self.ventana.configure(bg=self.color_fondo)
        
        # Variables
        self.vista_actual = None
        
        # Crear la interfaz
        self.crear_interfaz()
        self.mostrar_dashboard()
        
        # Si es primer ingreso, mostrar ventana de cambio de contraseña
        # después de que el dashboard esté visible
        if self.primer_ingreso and self.sistema_auth:
            self.ventana.after(500, self._mostrar_cambio_clave)
        
        # ========== INICIAR MONITOREO DE TIMEOUT ==========
        self.iniciar_monitoreo_timeout()
        # ==================================================
        
        self.ventana.mainloop()
    
    def crear_interfaz(self):
        """Crea la estructura principal del dashboard"""
        
        # HEADER - Barra superior
        self.frame_header = tk.Frame(self.ventana, bg=self.color_primario, height=70)
        self.frame_header.pack(side=tk.TOP, fill=tk.X)
        self.frame_header.pack_propagate(False)
        
        # Título del header
        label_titulo = tk.Label(
            self.frame_header,
            text="📦 SISTEMA DE INVENTARIO",
            font=("Segoe UI", 20, "bold"),
            bg=self.color_primario,
            fg="white"
        )
        label_titulo.pack(side=tk.LEFT, padx=30, pady=15)
        
        # Frame para información del usuario (derecha del header)
        frame_usuario = tk.Frame(self.frame_header, bg=self.color_primario)
        frame_usuario.pack(side=tk.RIGHT, padx=30)
        
        # Nombre del usuario
        label_usuario = tk.Label(
            frame_usuario,
            text=f"👤 {self.nombre_usuario}",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_primario,
            fg="white"
        )
        label_usuario.pack(anchor="e")
        
        # Rol del usuario
        label_rol = tk.Label(
            frame_usuario,
            text=f"🔑 {self.rol_usuario.capitalize()}",
            font=("Segoe UI", 9),
            bg=self.color_primario,
            fg="#BDC3C7"
        )
        label_rol.pack(anchor="e")
        
        # SIDEBAR - Barra lateral de navegación
        self.frame_sidebar = tk.Frame(self.ventana, bg=self.color_sidebar, width=250)
        self.frame_sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.frame_sidebar.pack_propagate(False)
        
        # Título del sidebar
        label_menu = tk.Label(
            self.frame_sidebar,
            text="MENÚ PRINCIPAL",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_sidebar,
            fg="white"
        )
        label_menu.pack(pady=20)
        
        # Botones del menú
        self.crear_boton_menu("🏠 Dashboard", self.mostrar_dashboard)
        self.crear_boton_menu("➕ Nuevo Artículo", self.mostrar_carga_articulos)
        self.crear_boton_menu("🔍 Consultar", self.mostrar_consulta)
        self.crear_boton_menu("📋 Listado Completo", self.mostrar_listado)
        self.crear_boton_menu("📊 Reportes", self.mostrar_reporte)
        
        # Separador
        tk.Frame(self.frame_sidebar, bg="#2C3E50", height=2).pack(fill=tk.X, padx=20, pady=20)
        
        # Botón de cerrar aplicación
        btn_salir = tk.Button(
            self.frame_sidebar,
            text="🚪 Cerrar Aplicación",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_acento,
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=self.cerrar_aplicacion,
            activebackground="#C0392B",
            activeforeground="white"
        )
        btn_salir.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20, ipady=12)
        
        btn_salir.bind("<Enter>", lambda e: btn_salir.config(bg="#C0392B"))
        btn_salir.bind("<Leave>", lambda e: btn_salir.config(bg=self.color_acento))
        
        # CONTENEDOR PRINCIPAL - Área de contenido
        self.frame_contenido = tk.Frame(self.ventana, bg=self.color_fondo)
        self.frame_contenido.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
    
    def crear_boton_menu(self, texto, comando):
        """Crea un botón para el menú lateral"""
        btn = tk.Button(
            self.frame_sidebar,
            text=texto,
            font=("Segoe UI", 11),
            bg=self.color_sidebar,
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            anchor="w",
            padx=20,
            command=comando,
            activebackground="#2C3E50",
            activeforeground="white"
        )
        btn.pack(fill=tk.X, padx=10, pady=5, ipady=12)
        
        # Efectos hover
        btn.bind("<Enter>", lambda e: btn.config(bg="#2C3E50"))
        btn.bind("<Leave>", lambda e: btn.config(bg=self.color_sidebar))
        
        return btn
    
    def limpiar_contenido(self):
        """Limpia el área de contenido"""
        # Desvincular eventos de scroll para evitar conflictos
        try:
            self.ventana.unbind_all("<MouseWheel>")
        except:
            pass
        
        for widget in self.frame_contenido.winfo_children():
            widget.destroy()
    
    # ========== MÉTODOS DE TIMEOUT DE SEGURIDAD ==========
    
    def iniciar_monitoreo_timeout(self):
        """Inicia el monitoreo de timeout de seguridad"""
        # Vincular eventos de actividad a toda la ventana y sus widgets
        self.vincular_eventos_actividad(self.ventana)
        
        # Iniciar verificación periódica
        self.verificar_timeout()
    
    def vincular_eventos_actividad(self, widget):
        """Vincula eventos de mouse y teclado recursivamente a todos los widgets"""
        # Eventos que resetean el timer
        eventos = ['<Motion>', '<Button>', '<Key>', '<MouseWheel>']
        
        for evento in eventos:
            try:
                widget.bind(evento, self.resetear_timeout, add='+')
            except:
                pass
        
        # Vincular recursivamente a todos los widgets hijos
        try:
            for child in widget.winfo_children():
                self.vincular_eventos_actividad(child)
        except:
            pass
    
    def resetear_timeout(self, event=None):
        """Resetea el timer de timeout cuando hay actividad"""
        self.ultima_actividad = time.time()
        self.ventana_advertencia_mostrada = False
    
    def verificar_timeout(self):
        """Verifica si se ha superado el tiempo de inactividad"""
        try:
            tiempo_inactivo = time.time() - self.ultima_actividad
            tiempo_restante = self.TIEMPO_TIMEOUT - tiempo_inactivo
            
            # Si superó el timeout, cerrar sesión
            if tiempo_inactivo >= self.TIEMPO_TIMEOUT:
                self.cerrar_sesion_por_inactividad()
                return
            
            # Si está cerca del timeout y no se ha mostrado advertencia
            if tiempo_restante <= self.TIEMPO_ADVERTENCIA and not self.ventana_advertencia_mostrada:
                self.mostrar_advertencia_timeout(int(tiempo_restante))
            
            # Continuar verificando cada 10 segundos
            self.timer_timeout = self.ventana.after(10000, self.verificar_timeout)
        except:
            # Si hay error, reintentar
            self.timer_timeout = self.ventana.after(10000, self.verificar_timeout)
    
    def mostrar_advertencia_timeout(self, segundos_restantes):
        """Muestra una advertencia de que la sesión está por expirar"""
        self.ventana_advertencia_mostrada = True
        
        respuesta = mb.askokcancel(
            "⏱️ Advertencia de Inactividad",
            f"Por seguridad, su sesión se cerrará en {segundos_restantes} segundos\n"
            f"debido a inactividad.\n\n"
            f"¿Desea mantener la sesión activa?\n\n"
            f"Haga clic en 'Aceptar' para continuar trabajando\n"
            f"o 'Cancelar' para cerrar sesión ahora.",
            icon='warning'
        )
        
        if respuesta:
            # Usuario quiere continuar, resetear timeout
            self.resetear_timeout()
        else:
            # Usuario acepta cerrar sesión
            self.cerrar_sesion_por_inactividad()
    
    def cerrar_sesion_por_inactividad(self):
        """Cierra la sesión del usuario por inactividad"""
        # Cancelar timer si existe
        if self.timer_timeout:
            try:
                self.ventana.after_cancel(self.timer_timeout)
            except:
                pass
        
        mb.showwarning(
            "🔒 Sesión Cerrada",
            "Su sesión ha sido cerrada automáticamente\n"
            "por inactividad (5 minutos sin actividad).\n\n"
            "Por favor, inicie sesión nuevamente.",
            icon='warning'
        )
        
        # Cerrar la ventana actual
        self.ventana.destroy()
        
        # Volver a abrir el login
        self.volver_al_login()
    
    def volver_al_login(self):
        """Abre nuevamente la ventana de login"""
        try:
            import login
            # Usar la misma configuración de BD que tenía el sistema
            usar_bd = self.sistema_auth.usar_bd if self.sistema_auth else True
            app = login.LoginApp(usar_bd=usar_bd)
            app.ejecutar()
        except Exception as e:
            print(f"Error al volver al login: {e}")
    
    # ========== FIN MÉTODOS DE TIMEOUT ==========
    
    def cerrar_aplicacion(self):
        """Cierra la aplicación con confirmación"""
        respuesta = mb.askyesno(
            "Cerrar Aplicación",
            "¿Está seguro que desea cerrar la aplicación?\n\n"
            "Se cerrará la sesión actual."
        )
        if respuesta:
            # Cancelar timer de timeout antes de cerrar
            if self.timer_timeout:
                try:
                    self.ventana.after_cancel(self.timer_timeout)
                except:
                    pass
            self.ventana.destroy()
    
    def crear_card(self, parent, titulo, valor, color, icono="📊"):
        """Crea una tarjeta de estadística"""
        card = tk.Frame(parent, bg=self.color_card, relief=tk.RAISED, bd=0)
        card.pack(side=tk.LEFT, padx=15, pady=15, ipadx=30, ipady=20)
        
        # Barra de color superior
        barra = tk.Frame(card, bg=color, height=5)
        barra.pack(fill=tk.X)
        
        # Contenido de la tarjeta
        frame_content = tk.Frame(card, bg=self.color_card)
        frame_content.pack(padx=30, pady=20)
        
        label_icono = tk.Label(
            frame_content,
            text=icono,
            font=("Segoe UI", 30),
            bg=self.color_card,
            fg=color
        )
        label_icono.pack()
        
        label_valor = tk.Label(
            frame_content,
            text=valor,
            font=("Segoe UI", 24, "bold"),
            bg=self.color_card,
            fg=self.color_texto
        )
        label_valor.pack()
        
        label_titulo = tk.Label(
            frame_content,
            text=titulo,
            font=("Segoe UI", 10),
            bg=self.color_card,
            fg="#7F8C8D"
        )
        label_titulo.pack()
        
        return card
    
    def mostrar_dashboard(self):
        """Muestra el dashboard principal con estadísticas"""
        self.limpiar_contenido()
        
        # Título de la sección
        label_titulo = tk.Label(
            self.frame_contenido,
            text="Dashboard - Resumen General",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w", padx=30, pady=(20, 10))
        
        # Frame para las cards de estadísticas
        frame_stats = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        frame_stats.pack(fill=tk.X, padx=15, pady=10)
        
        # Obtener estadísticas
        total_articulos = len(self.articulo1.recuperar_todos())
        
        # Cards de estadísticas
        self.crear_card(frame_stats, "Total Artículos", str(total_articulos), self.color_secundario, "📦")
        self.crear_card(frame_stats, "Nuevo Artículo", "+", self.color_exito, "➕")
        self.crear_card(frame_stats, "Consultas", "🔍", self.color_warning, "🔍")
        
        # Frame para la tabla de últimos artículos
        frame_tabla = tk.Frame(self.frame_contenido, bg=self.color_card)
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        label_tabla = tk.Label(
            frame_tabla,
            text="📋 Artículos Registrados",
            font=("Segoe UI", 14, "bold"),
            bg=self.color_card,
            fg=self.color_texto
        )
        label_tabla.pack(anchor="w", padx=20, pady=(20, 10))
        
        # Crear Treeview para mostrar artículos
        self.crear_tabla_articulos(frame_tabla)
    
    def crear_tabla_articulos(self, parent):
        """Crea una tabla moderna con Treeview"""
        # Frame para la tabla y scrollbar
        frame_tree = tk.Frame(parent, bg=self.color_card)
        frame_tree.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(frame_tree, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(frame_tree, orient=tk.HORIZONTAL)
        
        # Treeview con columna de imagen
        self.tree = ttk.Treeview(
            frame_tree,
            columns=("ID", "Descripción", "Precio", "Imagen"),
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set,
            height=15
        )
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        
        # Configurar columnas
        self.tree.heading("ID", text="ID")
        self.tree.heading("Descripción", text="Descripción")
        self.tree.heading("Precio", text="Precio ($)")
        self.tree.heading("Imagen", text="Estado Imagen")
        
        self.tree.column("ID", width=80, anchor="center")
        self.tree.column("Descripción", width=300, anchor="w")
        self.tree.column("Precio", width=120, anchor="e")
        self.tree.column("Imagen", width=120, anchor="center")
        
        # Posicionar elementos
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        
        frame_tree.grid_rowconfigure(0, weight=1)
        frame_tree.grid_columnconfigure(0, weight=1)
        
        # Estilo de la tabla
        style = ttk.Style()
        style.configure("Treeview",
                       background="white",
                       foreground=self.color_texto,
                       rowheight=35,
                       fieldbackground="white",
                       font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                       font=("Segoe UI", 10, "bold"),
                       background=self.color_secundario,
                       foreground="white")
        style.map("Treeview",
                 background=[("selected", self.color_secundario)],
                 foreground=[("selected", "white")])
        
        # Evento de selección
        self.tree.bind("<<TreeviewSelect>>", self.on_seleccionar_articulo)
        
        # Cargar datos
        self.actualizar_tabla()
    
    def on_seleccionar_articulo(self, event):
        """Maneja la selección de un artículo en la tabla"""
        seleccion = self.tree.selection()
        if not seleccion:
            return
        
        # Obtener datos del artículo seleccionado
        item = self.tree.item(seleccion[0])
        values = item['values']
        
        if not values:
            return
        
        codigo = values[0]
        descripcion = values[1]
        precio = values[2]
        
        # Consultar artículo para obtener ruta de imagen
        datos = (codigo,)
        respuesta = self.articulo1.consulta(datos)
        
        if len(respuesta) > 0:
            ruta_imagen = respuesta[0][3] if len(respuesta[0]) > 3 else None
            self._mostrar_preview_articulo(codigo, descripcion, precio, ruta_imagen)
    
    def _mostrar_preview_articulo(self, codigo, descripcion, precio, ruta_imagen):
        """Muestra el preview del artículo seleccionado"""
        # Limpiar preview anterior
        for widget in self.frame_preview_listado.winfo_children():
            widget.destroy()
        
        # Frame contenedor con scroll
        canvas = tk.Canvas(self.frame_preview_listado, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.frame_preview_listado, orient="vertical", command=canvas.yview)
        frame_content = tk.Frame(canvas, bg="white")
        
        frame_content.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=frame_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Contenido del preview
        content = tk.Frame(frame_content, bg="white")
        content.pack(fill=tk.BOTH, padx=10, pady=10)
        
        # Imagen
        if ruta_imagen and os.path.exists(ruta_imagen):
            try:
                # Guardar ruta de imagen actual para expandir
                self.ruta_imagen_actual = ruta_imagen
                
                img = Image.open(ruta_imagen)
                img.thumbnail((280, 280), Image.Resampling.LANCZOS)
                self.imagen_preview_listado = ImageTk.PhotoImage(img)
                
                frame_img = tk.Frame(content, bg="white", relief=tk.RIDGE, bd=2)
                frame_img.pack(pady=(0, 10))
                
                # Label de imagen clickeable
                label_img = tk.Label(
                    frame_img,
                    image=self.imagen_preview_listado,
                    bg="white",
                    cursor="hand2"
                )
                label_img.pack(padx=3, pady=3)
                label_img.bind("<Button-1>", lambda e: self._expandir_imagen(ruta_imagen))
                
                # Botón de vista previa
                boton_preview = tk.Button(
                    content,
                    text="🔍 VISTA PREVIA",
                    font=("Segoe UI", 9, "bold"),
                    bg=self.color_secundario,
                    fg="white",
                    relief=tk.FLAT,
                    cursor="hand2",
                    command=lambda: self._expandir_imagen(ruta_imagen)
                )
                boton_preview.pack(pady=(0, 15), ipadx=15, ipady=5)
                
                # Efectos hover
                boton_preview.bind("<Enter>", lambda e: boton_preview.config(bg="#2980B9"))
                boton_preview.bind("<Leave>", lambda e: boton_preview.config(bg=self.color_secundario))
                
            except Exception as e:
                print(f"Error al cargar imagen: {e}")
                self._mostrar_icono_sin_imagen(content)
        else:
            self.ruta_imagen_actual = None
            self._mostrar_icono_sin_imagen(content)
        
        # Información
        # Código
        frame_info_codigo = tk.Frame(content, bg="#E8F5E9", relief=tk.FLAT, bd=0)
        frame_info_codigo.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(
            frame_info_codigo,
            text="🆔 Código",
            font=("Segoe UI", 8, "bold"),
            bg="#E8F5E9",
            fg="#2E7D32"
        ).pack(anchor="w", padx=10, pady=(8, 2))
        
        tk.Label(
            frame_info_codigo,
            text=f"#{codigo}",
            font=("Segoe UI", 14, "bold"),
            bg="#E8F5E9",
            fg="#1B5E20"
        ).pack(anchor="w", padx=10, pady=(0, 8))
        
        # Descripción
        frame_info_desc = tk.Frame(content, bg="#E3F2FD", relief=tk.FLAT, bd=0)
        frame_info_desc.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(
            frame_info_desc,
            text="📝 Descripción",
            font=("Segoe UI", 8, "bold"),
            bg="#E3F2FD",
            fg="#1565C0"
        ).pack(anchor="w", padx=10, pady=(8, 2))
        
        tk.Label(
            frame_info_desc,
            text=descripcion,
            font=("Segoe UI", 11),
            bg="#E3F2FD",
            fg="#0D47A1",
            wraplength=260,
            justify=tk.LEFT
        ).pack(anchor="w", padx=10, pady=(0, 8))
        
        # Precio
        frame_info_precio = tk.Frame(content, bg="#FFF3E0", relief=tk.FLAT, bd=0)
        frame_info_precio.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(
            frame_info_precio,
            text="💰 Precio",
            font=("Segoe UI", 8, "bold"),
            bg="#FFF3E0",
            fg="#E65100"
        ).pack(anchor="w", padx=10, pady=(8, 2))
        
        tk.Label(
            frame_info_precio,
            text=precio,
            font=("Segoe UI", 16, "bold"),
            bg="#FFF3E0",
            fg="#E65100"
        ).pack(anchor="w", padx=10, pady=(0, 8))
    
    def _expandir_imagen(self, ruta_imagen):
        """Muestra la imagen en una ventana modal ampliada"""
        if not ruta_imagen or not os.path.exists(ruta_imagen):
            mb.showwarning(
                "Sin imagen",
                "No hay imagen disponible para mostrar."
            )
            return
        
        # Crear ventana modal
        ventana_preview = tk.Toplevel(self.ventana)
        ventana_preview.title("Vista Previa - Imagen del Artículo")
        ventana_preview.configure(bg="#2C3E50")
        ventana_preview.resizable(False, False)  # Deshabilitar maximizar y redimensionar
        ventana_preview.grab_set()
        
        try:
            # Cargar imagen original
            img_original = Image.open(ruta_imagen)
            
            # Obtener dimensiones de la pantalla
            ancho_pantalla = ventana_preview.winfo_screenwidth()
            alto_pantalla = ventana_preview.winfo_screenheight()
            
            # Calcular tamaño máximo (90% de la pantalla)
            max_ancho = int(ancho_pantalla * 0.9)
            max_alto = int(alto_pantalla * 0.9)
            
            # Redimensionar manteniendo proporción
            img_original.thumbnail((max_ancho, max_alto), Image.Resampling.LANCZOS)
            
            # Calcular tamaño de ventana basado en la imagen
            ancho_img, alto_img = img_original.size
            ancho_ventana = ancho_img + 40
            alto_ventana = alto_img + 100
            
            # Centrar ventana
            x = (ancho_pantalla - ancho_ventana) // 2
            y = (alto_pantalla - alto_ventana) // 2
            ventana_preview.geometry(f"{ancho_ventana}x{alto_ventana}+{x}+{y}")
            
            # Header
            frame_header = tk.Frame(ventana_preview, bg="#2C3E50")
            frame_header.pack(fill=tk.X, padx=10, pady=10)
            
            tk.Label(
                frame_header,
                text="🖼 Vista Previa de Imagen",
                font=("Segoe UI", 14, "bold"),
                bg="#2C3E50",
                fg="white"
            ).pack(side=tk.LEFT)
            
            tk.Label(
                frame_header,
                text=f"Tamaño: {ancho_img}x{alto_img} px",
                font=("Segoe UI", 9),
                bg="#2C3E50",
                fg="#BDC3C7"
            ).pack(side=tk.RIGHT)
            
            # Frame para imagen
            frame_img = tk.Frame(ventana_preview, bg="white", relief=tk.RIDGE, bd=3)
            frame_img.pack(padx=10, pady=(0, 10))
            
            # Mostrar imagen
            img_tk = ImageTk.PhotoImage(img_original)
            label_img = tk.Label(
                frame_img,
                image=img_tk,
                bg="white"
            )
            label_img.image = img_tk  # Mantener referencia
            label_img.pack(padx=5, pady=5)
            
            # Botón cerrar
            boton_cerrar = tk.Button(
                ventana_preview,
                text="✖ CERRAR",
                font=("Segoe UI", 10, "bold"),
                bg=self.color_acento,
                fg="white",
                relief=tk.FLAT,
                cursor="hand2",
                command=ventana_preview.destroy
            )
            boton_cerrar.pack(pady=(0, 10), ipadx=20, ipady=8)
            
            # Efectos hover
            boton_cerrar.bind("<Enter>", lambda e: boton_cerrar.config(bg="#C0392B"))
            boton_cerrar.bind("<Leave>", lambda e: boton_cerrar.config(bg=self.color_acento))
            
            # Cerrar con ESC
            ventana_preview.bind("<Escape>", lambda e: ventana_preview.destroy())
            
        except Exception as e:
            mb.showerror(
                "Error",
                f"No se pudo cargar la imagen:\n{str(e)}"
            )
            ventana_preview.destroy()
    
    def _mostrar_icono_sin_imagen(self, parent):
        """Muestra icono cuando no hay imagen"""
        frame_sin_img = tk.Frame(parent, bg="#F5F5F5", relief=tk.RIDGE, bd=2, height=150)
        frame_sin_img.pack(fill=tk.X, pady=(0, 15))
        frame_sin_img.pack_propagate(False)
        
        tk.Label(
            frame_sin_img,
            text="🖼",
            font=("Segoe UI", 40),
            bg="#F5F5F5",
            fg="#BDBDBD"
        ).pack(expand=True)
        
        tk.Label(
            frame_sin_img,
            text="Sin imagen",
            font=("Segoe UI", 8),
            bg="#F5F5F5",
            fg="#757575"
        ).pack()
    
    def _mostrar_mensaje_preview(self, mensaje):
        """Muestra mensaje en el área de preview"""
        for widget in self.frame_preview_listado.winfo_children():
            widget.destroy()
        
        frame_centrado = tk.Frame(self.frame_preview_listado, bg="white")
        frame_centrado.pack(expand=True)
        
        tk.Label(
            frame_centrado,
            text="📋",
            font=("Segoe UI", 50),
            bg="white",
            fg="#BDBDBD"
        ).pack(pady=(20, 10))
        
        tk.Label(
            frame_centrado,
            text=mensaje,
            font=("Segoe UI", 10),
            bg="white",
            fg="#757575",
            justify=tk.CENTER
        ).pack(pady=(0, 20))
    
    def actualizar_tabla(self):
        """Actualiza los datos de la tabla"""
        # Limpiar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Obtener datos
        articulos_list = self.articulo1.recuperar_todos()
        
        # Insertar datos con estado de imagen
        for articulo in articulos_list:
            # Verificar si tiene imagen
            tiene_imagen = articulo[3] if len(articulo) > 3 and articulo[3] else None
            
            if tiene_imagen and os.path.exists(tiene_imagen):
                estado_imagen = "✓ Con imagen"
            else:
                estado_imagen = "✗ Sin imagen"
            
            self.tree.insert("", tk.END, values=(
                articulo[0],
                articulo[1],
                formatear_precio_cop(articulo[2]),
                estado_imagen
            ))
    
    def _mostrar_cambio_clave(self):
        """Muestra la ventana de cambio de contraseña después de que el dashboard está visible"""
        from login import VentanaCambiarClave
        
        mb.showinfo(
            "⚠️ Primer Ingreso",
            "Por seguridad, debe cambiar su contraseña en el primer ingreso.\n\n"
            "Por favor, ingrese una nueva contraseña segura."
        )
        
        # Mostrar ventana de cambio de contraseña
        ventana_cambio = VentanaCambiarClave(
            self.ventana,
            self.sistema_auth,
            None  # No necesitamos callback porque ya estamos en el sistema
        )
        ventana_cambio.mostrar()
    
    def mostrar_carga_articulos(self):
        """Muestra el formulario para agregar artículos"""
        self.limpiar_contenido()
        
        # Título principal
        header_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        header_container.pack(fill=tk.X, padx=30, pady=(20, 15))
        
        label_titulo = tk.Label(
            header_container,
            text="➕ Nuevo Artículo",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w")
        
        label_desc_seccion = tk.Label(
            header_container,
            text="Complete el formulario para registrar un nuevo artículo en el inventario",
            font=("Segoe UI", 10),
            bg=self.color_fondo,
            fg="#7F8C8D"
        )
        label_desc_seccion.pack(anchor="w", pady=(5, 0))
        
        # Contenedor principal con scroll
        container_main = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        container_main.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 10))
        
        # Canvas para scroll
        canvas = tk.Canvas(container_main, bg=self.color_fondo, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container_main, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.color_fondo)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Scroll con rueda del mouse
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Card del formulario
        card_form = tk.Frame(scrollable_frame, bg=self.color_card, relief=tk.RAISED, bd=1)
        card_form.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Header del formulario
        header_form = tk.Frame(card_form, bg=self.color_exito)
        header_form.pack(fill=tk.X)
        
        label_header = tk.Label(
            header_form,
            text="📋 REGISTRO DE NUEVO ARTÍCULO",
            font=("Segoe UI", 13, "bold"),
            bg=self.color_exito,
            fg="white"
        )
        label_header.pack(pady=12)
        
        # Contenedor de campos con padding
        form_content = tk.Frame(card_form, bg=self.color_card)
        form_content.pack(fill=tk.BOTH, expand=True, padx=30, pady=25)
        
        # === DESCRIPCIÓN ===
        frame_desc_group = tk.Frame(form_content, bg=self.color_card)
        frame_desc_group.pack(fill=tk.X, pady=(0, 20))
        
        label_desc_title = tk.Label(
            frame_desc_group,
            text="📝 Descripción del Artículo",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg="#1976D2"
        )
        label_desc_title.pack(anchor="w", pady=(0, 8))
        
        self.descripcioncarga = tk.StringVar()
        entry_desc = tk.Entry(
            frame_desc_group,
            textvariable=self.descripcioncarga,
            font=("Segoe UI", 12),
            relief=tk.SOLID,
            bd=2,
            bg="white",
            fg=self.color_texto,
            insertbackground=self.color_secundario
        )
        entry_desc.pack(fill=tk.X, ipady=10)
        entry_desc.focus()
        
        tk.Label(
            frame_desc_group,
            text="Ingrese el nombre o descripción del producto",
            font=("Segoe UI", 8, "italic"),
            bg=self.color_card,
            fg="#7F8C8D"
        ).pack(anchor="w", pady=(3, 0))
        
        # === PRECIO ===
        frame_precio_group = tk.Frame(form_content, bg=self.color_card)
        frame_precio_group.pack(fill=tk.X, pady=(0, 20))
        
        label_precio_title = tk.Label(
            frame_precio_group,
            text="💰 Precio del Artículo",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg="#F57C00"
        )
        label_precio_title.pack(anchor="w", pady=(0, 8))
        
        frame_precio_input = tk.Frame(frame_precio_group, bg=self.color_card)
        frame_precio_input.pack(fill=tk.X)
        
        label_simbolo = tk.Label(
            frame_precio_input,
            text="$",
            font=("Segoe UI", 16, "bold"),
            bg=self.color_card,
            fg="#F57C00"
        )
        label_simbolo.pack(side=tk.LEFT, padx=(0, 8))
        
        self.preciocarga = tk.StringVar()
        entry_precio = tk.Entry(
            frame_precio_input,
            textvariable=self.preciocarga,
            font=("Segoe UI", 12),
            relief=tk.SOLID,
            bd=2,
            bg="white",
            fg=self.color_texto,
            insertbackground=self.color_secundario,
            width=20
        )
        entry_precio.pack(side=tk.LEFT, ipady=10)
        entry_precio.bind('<Return>', lambda e: self.agregar())
        
        tk.Label(
            frame_precio_group,
            text="Ingrese el precio en formato numérico (ej: 25.50)",
            font=("Segoe UI", 8, "italic"),
            bg=self.color_card,
            fg="#7F8C8D"
        ).pack(anchor="w", pady=(3, 0))
        
        # === IMAGEN ===
        frame_imagen_group = tk.Frame(form_content, bg=self.color_card)
        frame_imagen_group.pack(fill=tk.X, pady=(0, 20))
        
        label_imagen_title = tk.Label(
            frame_imagen_group,
            text="🖼 Imagen del Artículo (Opcional)",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg="#388E3C"
        )
        label_imagen_title.pack(anchor="w", pady=(0, 8))
        
        # Variable para almacenar ruta de imagen
        self.ruta_imagen = None
        
        # Frame para botón seleccionar
        frame_btn_imagen = tk.Frame(frame_imagen_group, bg=self.color_card)
        frame_btn_imagen.pack(fill=tk.X, pady=(0, 8))
        
        btn_seleccionar_imagen = tk.Button(
            frame_btn_imagen,
            text="📁 Seleccionar Imagen",
            font=("Segoe UI", 10, "bold"),
            bg="#4CAF50",
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=self.seleccionar_imagen,
            activebackground="#45a049",
            activeforeground="white"
        )
        btn_seleccionar_imagen.pack(side=tk.LEFT, ipadx=15, ipady=8)
        
        btn_seleccionar_imagen.bind("<Enter>", lambda e: btn_seleccionar_imagen.config(bg="#45a049"))
        btn_seleccionar_imagen.bind("<Leave>", lambda e: btn_seleccionar_imagen.config(bg="#4CAF50"))
        
        self.label_imagen_nombre = tk.Label(
            frame_btn_imagen,
            text="Ninguna imagen seleccionada",
            font=("Segoe UI", 9),
            bg=self.color_card,
            fg="#7F8C8D"
        )
        self.label_imagen_nombre.pack(side=tk.LEFT, padx=(15, 0))
        
        # Frame para preview (se mostrará cuando se seleccione imagen)
        self.frame_preview = tk.Frame(frame_imagen_group, bg=self.color_card)
        self.frame_preview.pack(fill=tk.X)
        
        # Separador
        tk.Frame(form_content, bg="#BDC3C7", height=1).pack(fill=tk.X, pady=20)
        
        # === BOTONES FIJOS ===
        frame_botones = tk.Frame(form_content, bg=self.color_card)
        frame_botones.pack(pady=(0, 10))
        
        # Botón Guardar
        btn_guardar = tk.Button(
            frame_botones,
            text="✓  GUARDAR ARTÍCULO",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_exito,
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=self.agregar,
            activebackground="#229954",
            activeforeground="white"
        )
        btn_guardar.pack(side=tk.LEFT, padx=8, ipadx=30, ipady=12)
        
        btn_guardar.bind("<Enter>", lambda e: btn_guardar.config(bg="#229954"))
        btn_guardar.bind("<Leave>", lambda e: btn_guardar.config(bg=self.color_exito))
        
        # Botón Limpiar
        def limpiar_formulario():
            self.descripcioncarga.set("")
            self.preciocarga.set("")
            self.ruta_imagen = None
            self.label_imagen_nombre.config(
                text="Ninguna imagen seleccionada",
                fg="#7F8C8D"
            )
            for widget in self.frame_preview.winfo_children():
                widget.destroy()
            entry_desc.focus()
        
        btn_limpiar = tk.Button(
            frame_botones,
            text="🗑  LIMPIAR CAMPOS",
            font=("Segoe UI", 11),
            bg="#95A5A6",
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=limpiar_formulario,
            activebackground="#7F8C8D",
            activeforeground="white"
        )
        btn_limpiar.pack(side=tk.LEFT, padx=8, ipadx=30, ipady=12)
        
        btn_limpiar.bind("<Enter>", lambda e: btn_limpiar.config(bg="#7F8C8D"))
        btn_limpiar.bind("<Leave>", lambda e: btn_limpiar.config(bg="#95A5A6"))
        
        # Tip informativo
        frame_tip = tk.Frame(form_content, bg="#E8F4F8", relief=tk.SOLID, bd=1)
        frame_tip.pack(fill=tk.X, pady=(15, 0))
        
        tk.Label(
            frame_tip,
            text="💡 Tip: Presione Enter después del precio para guardar rápidamente",
            font=("Segoe UI", 9),
            bg="#E8F4F8",
            fg="#1976D2"
        ).pack(padx=12, pady=10)
    
    def seleccionar_imagen(self):
        """Permite seleccionar una imagen para el artículo"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar Imagen del Artículo",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp"),
                ("JPEG", "*.jpg *.jpeg"),
                ("PNG", "*.png"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            try:
                # Guardar la ruta de la imagen
                self.ruta_imagen = archivo
                
                # Actualizar label con nombre del archivo
                nombre_archivo = os.path.basename(archivo)
                self.label_imagen_nombre.config(
                    text=f"✓ {nombre_archivo}",
                    fg="#27AE60",
                    font=("Segoe UI", 9, "bold")
                )
                
                # Limpiar preview anterior
                for widget in self.frame_preview.winfo_children():
                    widget.destroy()
                
                # Cargar y mostrar vista previa compacta
                imagen = Image.open(archivo)
                
                # Redimensionar para vista previa compacta
                max_width = 150
                max_height = 150
                imagen.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
                
                # Convertir a PhotoImage
                self.imagen_preview = ImageTk.PhotoImage(imagen)
                
                # Frame para preview con borde
                frame_preview_container = tk.Frame(
                    self.frame_preview, 
                    bg="#E8F5E9",
                    relief=tk.RIDGE,
                    bd=2
                )
                frame_preview_container.pack(pady=10)
                
                # Label con la imagen clickeable
                label_preview = tk.Label(
                    frame_preview_container,
                    image=self.imagen_preview,
                    bg="white",
                    cursor="hand2"
                )
                label_preview.pack(padx=3, pady=3)
                label_preview.bind("<Button-1>", lambda e: self._expandir_imagen(archivo))
                
                # Botón de vista previa
                boton_preview = tk.Button(
                    self.frame_preview,
                    text="🔍 VISTA PREVIA",
                    font=("Segoe UI", 8, "bold"),
                    bg=self.color_secundario,
                    fg="white",
                    relief=tk.FLAT,
                    cursor="hand2",
                    command=lambda: self._expandir_imagen(archivo)
                )
                boton_preview.pack(pady=(5, 3), ipadx=10, ipady=3)
                
                # Efectos hover
                boton_preview.bind("<Enter>", lambda e: boton_preview.config(bg="#2980B9"))
                boton_preview.bind("<Leave>", lambda e: boton_preview.config(bg=self.color_secundario))
                
                # Label informativo compacto
                tk.Label(
                    self.frame_preview,
                    text="✓ Vista previa cargada",
                    font=("Segoe UI", 8),
                    bg=self.color_card,
                    fg="#27AE60"
                ).pack()
                
            except Exception as e:
                DialogoPersonalizado.mostrar(
                    'error',
                    'Error al Cargar Imagen',
                    f"No se pudo cargar la imagen seleccionada.\n\nError: {str(e)}",
                    self.ventana
                )
                self.ruta_imagen = None
    
    def agregar(self):
        """Agrega un nuevo artículo"""
        descripcion = self.descripcioncarga.get().strip()
        precio = self.preciocarga.get().strip()
        
        if not descripcion or not precio:
            DialogoPersonalizado.mostrar(
                'advertencia',
                'Campos Incompletos',
                "Por favor complete todos los campos antes de continuar.\n\n" +
                "• Descripción del artículo\n" +
                "• Precio",
                self.ventana
            )
            return
        
        try:
            precio_float = float(precio)
            if precio_float < 0:
                DialogoPersonalizado.mostrar(
                    'advertencia',
                    'Precio Inválido',
                    "El precio no puede ser un valor negativo.\n\n" +
                    "Por favor ingrese un precio válido.",
                    self.ventana
                )
                return
        except ValueError:
            DialogoPersonalizado.mostrar(
                'error',
                'Error de Formato',
                "El precio debe ser un número válido.\n\n" +
                "Ejemplos correctos:\n" +
                "• 25\n" +
                "• 99.99\n" +
                "• 1500.50",
                self.ventana
            )
            return
        
        # Procesar imagen si fue seleccionada
        ruta_imagen_guardada = None
        if self.ruta_imagen:
            try:
                # Crear carpeta de imágenes si no existe
                carpeta_imagenes = os.path.join(os.path.dirname(__file__), "imagenes_articulos")
                if not os.path.exists(carpeta_imagenes):
                    os.makedirs(carpeta_imagenes)
                
                # Generar nombre único para la imagen
                extension = os.path.splitext(self.ruta_imagen)[1]
                nombre_imagen = f"{descripcion.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{extension}"
                ruta_destino = os.path.join(carpeta_imagenes, nombre_imagen)
                
                # Copiar imagen a la carpeta del proyecto
                shutil.copy2(self.ruta_imagen, ruta_destino)
                ruta_imagen_guardada = ruta_destino
                
            except Exception as e:
                print(f"Error al guardar imagen: {e}")
                ruta_imagen_guardada = None
        
        # Guardar en base de datos
        datos = (descripcion, precio, ruta_imagen_guardada)
        self.articulo1.alta(datos)
        
        mensaje_imagen = "\n🖼 Con imagen" if ruta_imagen_guardada else ""
        
        # Mostrar diálogo con imagen del artículo si existe
        DialogoPersonalizado.mostrar(
            'exito',
            'Artículo Registrado',
            f"El artículo se ha guardado exitosamente.\n\n" +
            f"📝 Descripción: {descripcion}\n" +
            f"💰 Precio: {formatear_precio_cop(precio_float)}{mensaje_imagen}\n\n" +
            "El artículo ya está disponible en el inventario.",
            self.ventana,
            imagen_path=ruta_imagen_guardada
        )
        
        # Limpiar campos
        self.descripcioncarga.set("")
        self.preciocarga.set("")
        self.ruta_imagen = None
        self.label_imagen_nombre.config(
            text="Ninguna imagen seleccionada",
            fg="#7F8C8D"
        )
        # Limpiar preview
        for widget in self.frame_preview.winfo_children():
            widget.destroy()
    
    def mostrar_consulta(self):
        """Muestra el formulario de consulta por código"""
        self.limpiar_contenido()
        
        # Header con título y descripción
        header_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        header_container.pack(fill=tk.X, padx=30, pady=(20, 15))
        
        label_titulo = tk.Label(
            header_container,
            text="🔍 Consultar Artículo",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w")
        
        label_desc_seccion = tk.Label(
            header_container,
            text="Ingrese el código del artículo para ver su información completa",
            font=("Segoe UI", 10),
            bg=self.color_fondo,
            fg="#7F8C8D"
        )
        label_desc_seccion.pack(anchor="w", pady=(5, 0))
        
        # Card de búsqueda simplificado
        card_busqueda = tk.Frame(self.frame_contenido, bg=self.color_card, relief=tk.FLAT, bd=0)
        card_busqueda.pack(fill=tk.X, padx=30, pady=(0, 15))
        
        frame_busqueda = tk.Frame(card_busqueda, bg=self.color_card)
        frame_busqueda.pack(padx=20, pady=20)
        
        label_codigo = tk.Label(
            frame_busqueda,
            text="🔢 Código del Artículo",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg=self.color_secundario
        )
        label_codigo.pack(anchor="w", pady=(0, 8))
        
        # Contenedor con efecto de profundidad para el campo de búsqueda
        search_shadow = tk.Frame(frame_busqueda, bg="#BDBDBD")
        search_shadow.pack(fill=tk.X)
        
        search_container = tk.Frame(search_shadow, bg="#FFFFFF", relief=tk.RAISED, bd=2)
        search_container.pack(fill=tk.X, padx=(0, 2), pady=(0, 2))
        
        frame_search_bar = tk.Frame(search_container, bg="#FFFFFF")
        frame_search_bar.pack(fill=tk.X, padx=12, pady=12)
        
        # Campo de entrada con borde interno
        entry_wrapper = tk.Frame(frame_search_bar, bg="#E0E0E0", relief=tk.SUNKEN, bd=1)
        entry_wrapper.pack(side=tk.LEFT, fill=tk.Y)
        
        self.codigo = tk.StringVar()
        entry_codigo = tk.Entry(
            entry_wrapper,
            textvariable=self.codigo,
            font=("Segoe UI", 13, "bold"),
            relief=tk.FLAT,
            bg="white",
            fg="#1565C0",
            width=20
        )
        entry_codigo.pack(ipady=10, padx=10)
        entry_codigo.focus()
        entry_codigo.bind('<Return>', lambda e: self.consultar())
        
        # Botón de búsqueda mejorado
        btn_shadow = tk.Frame(frame_search_bar, bg="#1976D2")
        btn_shadow.pack(side=tk.LEFT, padx=(12, 0))
        
        btn_consultar = tk.Button(
            btn_shadow,
            text="🔍  BUSCAR ARTÍCULO",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_secundario,
            fg="white",
            relief=tk.RAISED,
            bd=2,
            cursor="hand2",
            command=self.consultar,
            activebackground="#2980B9",
            activeforeground="white"
        )
        btn_consultar.pack(ipadx=20, ipady=10)
        
        btn_consultar.bind("<Enter>", lambda e: btn_consultar.config(bg="#2980B9"))
        btn_consultar.bind("<Leave>", lambda e: btn_consultar.config(bg=self.color_secundario))
        
        # Card para resultados
        self.card_resultado = tk.Frame(self.frame_contenido, bg=self.color_card, relief=tk.RAISED, bd=1)
        self.card_resultado.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        
        header_resultado = tk.Frame(self.card_resultado, bg=self.color_secundario)
        header_resultado.pack(fill=tk.X)
        
        tk.Label(
            header_resultado,
            text="📄 INFORMACIÓN DEL ARTÍCULO",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_secundario,
            fg="white"
        ).pack(pady=12)
        
        # Contenedor con scroll para resultados
        container_scroll = tk.Frame(self.card_resultado, bg=self.color_card)
        container_scroll.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(container_scroll, bg=self.color_card, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container_scroll, orient="vertical", command=canvas.yview)
        frame_resultado_content = tk.Frame(canvas, bg=self.color_card)
        
        frame_resultado_content.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=frame_resultado_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Padding interno
        content_wrapper = tk.Frame(frame_resultado_content, bg=self.color_card)
        content_wrapper.pack(fill=tk.BOTH, padx=30, pady=25)
        
        # === LAYOUT DE DOS COLUMNAS ===
        frame_columnas = tk.Frame(content_wrapper, bg=self.color_card)
        frame_columnas.pack(fill=tk.BOTH, expand=True)
        
        # COLUMNA IZQUIERDA - IMAGEN
        columna_izquierda = tk.Frame(frame_columnas, bg=self.color_card, width=300)
        columna_izquierda.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))
        columna_izquierda.pack_propagate(False)
        
        # Container con efecto de sombra para la imagen
        shadow_frame = tk.Frame(columna_izquierda, bg="#BDBDBD")
        shadow_frame.pack(fill=tk.BOTH, expand=True)
        
        imagen_outer = tk.Frame(shadow_frame, bg="#FFFFFF", relief=tk.RAISED, bd=2)
        imagen_outer.pack(fill=tk.BOTH, expand=True, padx=(0, 2), pady=(0, 2))
        
        # Título de imagen con gradiente visual
        frame_titulo_imagen = tk.Frame(imagen_outer, bg="#8E24AA", relief=tk.FLAT, bd=0)
        frame_titulo_imagen.pack(fill=tk.X)
        
        tk.Label(
            frame_titulo_imagen,
            text="🖼  IMAGEN DEL ARTÍCULO",
            font=("Segoe UI", 10, "bold"),
            bg="#8E24AA",
            fg="white"
        ).pack(pady=10)
        
        # Frame para mostrar imagen o mensaje con borde interno
        imagen_inner = tk.Frame(imagen_outer, bg="#E0E0E0", relief=tk.SUNKEN, bd=1)
        imagen_inner.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        
        self.frame_imagen_display = tk.Frame(imagen_inner, bg="#F5F5F5", relief=tk.FLAT)
        self.frame_imagen_display.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # COLUMNA DERECHA - INFORMACIÓN
        columna_derecha = tk.Frame(frame_columnas, bg=self.color_card)
        columna_derecha.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Card contenedor de información con efecto de elevación
        shadow_info = tk.Frame(columna_derecha, bg="#BDBDBD")
        shadow_info.pack(fill=tk.BOTH, expand=True)
        
        info_container = tk.Frame(shadow_info, bg="#FFFFFF", relief=tk.RAISED, bd=2)
        info_container.pack(fill=tk.BOTH, expand=True, padx=(0, 2), pady=(0, 2))
        
        info_padding = tk.Frame(info_container, bg="#FFFFFF")
        info_padding.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Código con diseño mejorado
        frame_codigo = tk.Frame(info_padding, bg="#E8F5E9", relief=tk.GROOVE, bd=2)
        frame_codigo.pack(fill=tk.X, pady=(0, 15))
        
        frame_codigo_content = tk.Frame(frame_codigo, bg="#E8F5E9")
        frame_codigo_content.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_codigo_content,
            text="🆔 CÓDIGO DEL ARTÍCULO",
            font=("Segoe UI", 9, "bold"),
            bg="#E8F5E9",
            fg="#1B5E20"
        ).pack(anchor="w")
        
        self.codigo_resultado = tk.StringVar()
        tk.Label(
            frame_codigo_content,
            textvariable=self.codigo_resultado,
            font=("Segoe UI", 20, "bold"),
            bg="#E8F5E9",
            fg="#2E7D32"
        ).pack(anchor="w", pady=(5, 0))
        
        # Descripción (editable) con diseño mejorado
        frame_desc = tk.Frame(info_padding, bg="#E3F2FD", relief=tk.GROOVE, bd=2)
        frame_desc.pack(fill=tk.X, pady=(0, 15))
        
        frame_desc_content = tk.Frame(frame_desc, bg="#E3F2FD")
        frame_desc_content.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_desc_content,
            text="📝 DESCRIPCIÓN",
            font=("Segoe UI", 9, "bold"),
            bg="#E3F2FD",
            fg="#0D47A1"
        ).pack(anchor="w")
        
        self.descripcion = tk.StringVar()
        entry_desc_container = tk.Frame(frame_desc_content, bg="#FFFFFF", relief=tk.SUNKEN, bd=1)
        entry_desc_container.pack(fill=tk.X, pady=(8, 0))
        
        self.entry_descripcion_consulta = tk.Entry(
            entry_desc_container,
            textvariable=self.descripcion,
            font=("Segoe UI", 12),
            bg="#FFFFFF",
            fg="#0D47A1",
            relief=tk.FLAT,
            state="readonly",
            readonlybackground="#FFFFFF",
            disabledbackground="#F5F5F5",
            disabledforeground="#757575"
        )
        self.entry_descripcion_consulta.pack(fill=tk.X, padx=8, pady=6)
        
        # Precio (editable) con diseño mejorado
        frame_precio = tk.Frame(info_padding, bg="#FFF3E0", relief=tk.GROOVE, bd=2)
        frame_precio.pack(fill=tk.X, pady=(0, 0))
        
        frame_precio_content = tk.Frame(frame_precio, bg="#FFF3E0")
        frame_precio_content.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_precio_content,
            text="💰 PRECIO UNITARIO",
            font=("Segoe UI", 9, "bold"),
            bg="#FFF3E0",
            fg="#E65100"
        ).pack(anchor="w")
        
        precio_display_frame = tk.Frame(frame_precio_content, bg="#FFF3E0")
        precio_display_frame.pack(anchor="w", pady=(8, 0))
        
        tk.Label(
            precio_display_frame,
            text="$",
            font=("Segoe UI", 16, "bold"),
            bg="#FFF3E0",
            fg="#F57C00"
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        self.precio = tk.StringVar()
        entry_precio_container = tk.Frame(precio_display_frame, bg="#FFFFFF", relief=tk.SUNKEN, bd=1)
        entry_precio_container.pack(side=tk.LEFT)
        
        self.entry_precio_consulta = tk.Entry(
            entry_precio_container,
            textvariable=self.precio,
            font=("Segoe UI", 16, "bold"),
            bg="#FFFFFF",
            fg="#E65100",
            relief=tk.FLAT,
            state="readonly",
            readonlybackground="#FFFFFF",
            disabledbackground="#F5F5F5",
            disabledforeground="#757575",
            width=15
        )
        self.entry_precio_consulta.pack(padx=8, pady=4)
        
        # Botón cambiar imagen (inicialmente oculto) - diseño mejorado
        self.frame_btn_cambiar_imagen = tk.Frame(columna_izquierda, bg=self.color_card)
        self.frame_btn_cambiar_imagen.pack(fill=tk.X, pady=(12, 0))
        self.frame_btn_cambiar_imagen.pack_forget()
        
        btn_cambiar_container = tk.Frame(self.frame_btn_cambiar_imagen, bg="#BDBDBD")
        btn_cambiar_container.pack(fill=tk.X)
        
        btn_cambiar_inner = tk.Frame(btn_cambiar_container, bg="#6A1B9A")
        btn_cambiar_inner.pack(fill=tk.X, padx=(0, 2), pady=(0, 2))
        
        self.btn_cambiar_imagen_consulta = tk.Button(
            btn_cambiar_inner,
            text="📁  CAMBIAR IMAGEN",
            font=("Segoe UI", 10, "bold"),
            bg="#8E24AA",
            fg="white",
            activebackground="#4A148C",
            activeforeground="white",
            relief=tk.RAISED,
            bd=2,
            cursor="hand2",
            command=self.seleccionar_imagen_consulta
        )
        self.btn_cambiar_imagen_consulta.pack(fill=tk.X, padx=10, ipady=8)
        
        # Efectos hover para botón cambiar imagen
        def on_enter_cambiar(e):
            self.btn_cambiar_imagen_consulta.config(bg="#7B1FA2")
        
        def on_leave_cambiar(e):
            self.btn_cambiar_imagen_consulta.config(bg="#8E24AA")
        
        self.btn_cambiar_imagen_consulta.bind('<Enter>', on_enter_cambiar)
        self.btn_cambiar_imagen_consulta.bind('<Leave>', on_leave_cambiar)
        
        # Variables para modo edición
        self.modo_edicion = False
        self.articulo_editando = None
        self.ruta_imagen_consulta = None
        
        # Separador decorativo antes de los botones
        frame_sep = tk.Frame(content_wrapper, bg=self.color_card, height=30)
        frame_sep.pack(fill=tk.X)
        
        tk.Frame(frame_sep, bg="#E0E0E0", height=1).pack(fill=tk.X, pady=15)
        
        # Frame para botones de acción - centrado
        frame_botones_container = tk.Frame(content_wrapper, bg=self.color_card)
        frame_botones_container.pack(pady=(5, 15))
        
        frame_botones_accion = tk.Frame(frame_botones_container, bg=self.color_card)
        frame_botones_accion.pack()
        
        # Botón Modificar/Editar
        self.btn_modificar = tk.Button(
            frame_botones_accion,
            text="✏️ MODIFICAR",
            font=("Segoe UI", 10, "bold"),
            bg="#F39C12",
            fg="white",
            relief=tk.RAISED,
            bd=0,
            cursor="hand2",
            command=self.activar_edicion,
            activebackground="#D68910",
            activeforeground="white",
            state=tk.DISABLED
        )
        self.btn_modificar.pack(side=tk.LEFT, padx=4, ipadx=18, ipady=10)
        
        # Botón Guardar Cambios (inicialmente oculto)
        self.btn_guardar_cambios = tk.Button(
            frame_botones_accion,
            text="✅ GUARDAR",
            font=("Segoe UI", 10, "bold"),
            bg="#27AE60",
            fg="white",
            relief=tk.RAISED,
            bd=0,
            cursor="hand2",
            command=self.guardar_modificacion,
            activebackground="#229954",
            activeforeground="white"
        )
        self.btn_guardar_cambios.pack(side=tk.LEFT, padx=4, ipadx=18, ipady=10)
        self.btn_guardar_cambios.pack_forget()
        
        # Botón Cancelar (inicialmente oculto)
        self.btn_cancelar_edicion = tk.Button(
            frame_botones_accion,
            text="❌ CANCELAR",
            font=("Segoe UI", 10, "bold"),
            bg="#E74C3C",
            fg="white",
            relief=tk.RAISED,
            bd=0,
            cursor="hand2",
            command=self.cancelar_edicion,
            activebackground="#C0392B",
            activeforeground="white"
        )
        self.btn_cancelar_edicion.pack(side=tk.LEFT, padx=4, ipadx=18, ipady=10)
        self.btn_cancelar_edicion.pack_forget()
        
        # Botón generar factura
        self.btn_generar_factura = tk.Button(
            frame_botones_accion,
            text="🖨️ FACTURA",
            font=("Segoe UI", 10, "bold"),
            bg="#8E44AD",
            fg="white",
            relief=tk.RAISED,
            bd=0,
            cursor="hand2",
            command=self.generar_factura,
            activebackground="#6C3483",
            activeforeground="white",
            state=tk.DISABLED
        )
        self.btn_generar_factura.pack(side=tk.LEFT, padx=4, ipadx=18, ipady=10)
        
        def on_enter_factura(e):
            if self.btn_generar_factura['state'] == tk.NORMAL:
                self.btn_generar_factura.config(bg="#6C3483")
        
        def on_leave_factura(e):
            if self.btn_generar_factura['state'] == tk.NORMAL:
                self.btn_generar_factura.config(bg="#8E44AD")
        
        self.btn_generar_factura.bind("<Enter>", on_enter_factura)
        self.btn_generar_factura.bind("<Leave>", on_leave_factura)
        
        # Efectos hover para botones de edición
        self.btn_modificar.bind("<Enter>", lambda e: self.btn_modificar.config(bg="#D68910") if self.btn_modificar['state'] == tk.NORMAL else None)
        self.btn_modificar.bind("<Leave>", lambda e: self.btn_modificar.config(bg="#F39C12") if self.btn_modificar['state'] == tk.NORMAL else None)
        
        self.btn_guardar_cambios.bind("<Enter>", lambda e: self.btn_guardar_cambios.config(bg="#229954"))
        self.btn_guardar_cambios.bind("<Leave>", lambda e: self.btn_guardar_cambios.config(bg="#27AE60"))
        
        self.btn_cancelar_edicion.bind("<Enter>", lambda e: self.btn_cancelar_edicion.config(bg="#7F8C8D"))
        self.btn_cancelar_edicion.bind("<Leave>", lambda e: self.btn_cancelar_edicion.config(bg="#95A5A6"))
        
        self.btn_cambiar_imagen_consulta.bind("<Enter>", lambda e: self.btn_cambiar_imagen_consulta.config(bg="#4A148C"))
        self.btn_cambiar_imagen_consulta.bind("<Leave>", lambda e: self.btn_cambiar_imagen_consulta.config(bg="#6A1B9A"))
    
    def consultar(self):
        """Consulta un artículo por código"""
        codigo = self.codigo.get().strip()
        
        if not codigo:
            DialogoPersonalizado.mostrar(
                'advertencia',
                'Campo Vacío',
                "Por favor ingrese un código para realizar la búsqueda.",
                self.ventana
            )
            return
        
        try:
            codigo_int = int(codigo)
        except ValueError:
            DialogoPersonalizado.mostrar(
                'error',
                'Formato Incorrecto',
                "El código debe ser un número válido.\n\n" +
                "Ejemplos: 1, 25, 100",
                self.ventana
            )
            return
        
        datos = (codigo,)
        respuesta = self.articulo1.consulta(datos)
        
        if len(respuesta) > 0:
            self.codigo_resultado.set(f"#{respuesta[0][0]}")
            self.descripcion.set(respuesta[0][1])
            self.precio.set(formatear_precio_cop(respuesta[0][2]))
            
            # Habilitar botones
            self.btn_generar_factura.config(state=tk.NORMAL)
            self.btn_modificar.config(state=tk.NORMAL)
            
            # Guardar datos del artículo actual
            ruta_imagen = respuesta[0][3] if len(respuesta[0]) > 3 else None
            
            self.articulo_actual = {
                'codigo': respuesta[0][0],
                'descripcion': respuesta[0][1],
                'precio': respuesta[0][2],
                'imagen': ruta_imagen
            }
            
            # Guardar artículo para edición
            self.articulo_editando = self.articulo_actual.copy()
            self.ruta_imagen_consulta = ruta_imagen
            
            # Limpiar contenido anterior
            for widget in self.frame_imagen_display.winfo_children():
                widget.destroy()
            
            if ruta_imagen and os.path.exists(ruta_imagen):
                try:
                    # Cargar y redimensionar imagen
                    img = Image.open(ruta_imagen)
                    img.thumbnail((280, 350), Image.Resampling.LANCZOS)
                    
                    # Crear PhotoImage y guardar referencia
                    self.imagen_consulta = ImageTk.PhotoImage(img)
                    
                    # Centrar la imagen verticalmente
                    frame_centrado = tk.Frame(self.frame_imagen_display, bg="#F5F5F5")
                    frame_centrado.pack(expand=True)
                    
                    # Mostrar imagen clickeable
                    label_img = tk.Label(
                        frame_centrado, 
                        image=self.imagen_consulta,
                        bg="#F5F5F5",
                        bd=0,
                        relief=tk.FLAT,
                        cursor="hand2"
                    )
                    label_img.pack(pady=(15, 10))
                    label_img.bind("<Button-1>", lambda e: self._expandir_imagen(ruta_imagen))
                    
                    # Botón de vista previa
                    boton_preview = tk.Button(
                        frame_centrado,
                        text="🔍 VISTA PREVIA",
                        font=("Segoe UI", 9, "bold"),
                        bg=self.color_secundario,
                        fg="white",
                        relief=tk.FLAT,
                        cursor="hand2",
                        command=lambda: self._expandir_imagen(ruta_imagen)
                    )
                    boton_preview.pack(pady=(0, 15), ipadx=15, ipady=5)
                    
                    # Efectos hover
                    boton_preview.bind("<Enter>", lambda e: boton_preview.config(bg="#2980B9"))
                    boton_preview.bind("<Leave>", lambda e: boton_preview.config(bg=self.color_secundario))
                    
                except Exception as e:
                    print(f"Error al cargar imagen: {e}")
                    self._mostrar_mensaje_sin_imagen("⚠ Error al cargar\nla imagen")
            else:
                # Mostrar mensaje cuando no hay imagen
                self._mostrar_mensaje_sin_imagen("Sin imagen\nde referencia")
        else:
            self.codigo_resultado.set('')
            self.descripcion.set('No se encontró ningún artículo')
            self.precio.set('---')
            # Deshabilitar botones
            self.btn_generar_factura.config(state=tk.DISABLED)
            self.btn_modificar.config(state=tk.DISABLED)
            self.articulo_actual = None
            self.articulo_editando = None
            # Limpiar área de imagen
            for widget in self.frame_imagen_display.winfo_children():
                widget.destroy()
            DialogoPersonalizado.mostrar(
                'info',
                'Artículo No Encontrado',
                f"No existe un artículo con el código {codigo}.\n\n" +
                "Verifique el código e intente nuevamente.",
                self.ventana
            )
    
    def activar_edicion(self):
        """Activa el modo de edición para modificar el artículo"""
        self.modo_edicion = True
        
        # Habilitar campos para edición
        self.entry_descripcion_consulta.config(state="normal", relief=tk.SOLID, bd=2)
        self.entry_precio_consulta.config(state="normal", relief=tk.SOLID, bd=2)
        
        # Limpiar el formato del precio para editar solo el número
        # Quitar $ y puntos de miles, reemplazar coma decimal por punto
        precio_actual = self.precio.get().replace('$', '').replace('.', '').replace(',', '.')
        self.precio.set(precio_actual)
        
        # Mostrar botón para cambiar imagen
        self.frame_btn_cambiar_imagen.pack(fill=tk.X, pady=(10, 0))
        
        # Ocultar botones normales y mostrar botones de edición
        self.btn_modificar.pack_forget()
        self.btn_generar_factura.pack_forget()
        self.btn_guardar_cambios.pack(side=tk.LEFT, padx=5, ipadx=20, ipady=10)
        self.btn_cancelar_edicion.pack(side=tk.LEFT, padx=5, ipadx=20, ipady=10)
    
    def cancelar_edicion(self):
        """Cancela el modo de edición y restaura los valores originales"""
        self.modo_edicion = False
        
        # Restaurar valores originales
        if self.articulo_editando:
            self.descripcion.set(self.articulo_editando['descripcion'])
            self.precio.set(formatear_precio_cop(self.articulo_editando['precio']))
            self.ruta_imagen_consulta = self.articulo_editando['imagen']
        
        # Deshabilitar campos
        self.entry_descripcion_consulta.config(state="readonly", relief=tk.FLAT, bd=0)
        self.entry_precio_consulta.config(state="readonly", relief=tk.FLAT, bd=0)
        
        # Ocultar botón de cambiar imagen
        self.frame_btn_cambiar_imagen.pack_forget()
        
        # Restaurar botones normales
        self.btn_guardar_cambios.pack_forget()
        self.btn_cancelar_edicion.pack_forget()
        self.btn_modificar.pack(side=tk.LEFT, padx=5, ipadx=20, ipady=10)
        self.btn_generar_factura.pack(pady=(0, 10), ipadx=25, ipady=10)
        
        # Recargar imagen original si cambió
        for widget in self.frame_imagen_display.winfo_children():
            widget.destroy()
        
        if self.ruta_imagen_consulta and os.path.exists(self.ruta_imagen_consulta):
            try:
                img = Image.open(self.ruta_imagen_consulta)
                img.thumbnail((280, 350), Image.Resampling.LANCZOS)
                self.imagen_consulta = ImageTk.PhotoImage(img)
                
                frame_centrado = tk.Frame(self.frame_imagen_display, bg="#F5F5F5")
                frame_centrado.pack(expand=True)
                
                tk.Label(
                    frame_centrado,
                    image=self.imagen_consulta,
                    bg="#F5F5F5",
                    bd=0,
                    relief=tk.FLAT
                ).pack(pady=15)
            except:
                self._mostrar_mensaje_sin_imagen("Sin imagen\nde referencia")
        else:
            self._mostrar_mensaje_sin_imagen("Sin imagen\nde referencia")
    
    def seleccionar_imagen_consulta(self):
        """Permite seleccionar una nueva imagen para el artículo en edición"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar Nueva Imagen",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp"),
                ("JPEG", "*.jpg *.jpeg"),
                ("PNG", "*.png"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if archivo:
            try:
                self.ruta_imagen_consulta = archivo
                
                # Mostrar preview de nueva imagen
                for widget in self.frame_imagen_display.winfo_children():
                    widget.destroy()
                
                img = Image.open(archivo)
                img.thumbnail((280, 350), Image.Resampling.LANCZOS)
                self.imagen_consulta = ImageTk.PhotoImage(img)
                
                frame_centrado = tk.Frame(self.frame_imagen_display, bg="#F5F5F5")
                frame_centrado.pack(expand=True)
                
                tk.Label(
                    frame_centrado,
                    image=self.imagen_consulta,
                    bg="#F5F5F5",
                    bd=0,
                    relief=tk.FLAT
                ).pack(pady=15)
                
                # Mensaje de confirmación con badge
                badge_frame = tk.Frame(frame_centrado, bg="#C8E6C9", relief=tk.RIDGE, bd=1)
                badge_frame.pack(pady=(5, 0))
                
                tk.Label(
                    badge_frame,
                    text="✓ Nueva imagen seleccionada",
                    font=("Segoe UI", 9, "bold"),
                    bg="#C8E6C9",
                    fg="#1B5E20"
                ).pack(padx=12, pady=5)
                
            except Exception as e:
                DialogoPersonalizado.mostrar(
                    'error',
                    'Error al Cargar Imagen',
                    f"No se pudo cargar la imagen seleccionada.\n\nError: {str(e)}",
                    self.ventana
                )
    
    def guardar_modificacion(self):
        """Guarda los cambios realizados al artículo"""
        descripcion = self.descripcion.get().strip()
        # Limpiar formato: quitar $, puntos de miles, y reemplazar coma decimal por punto
        precio_str = self.precio.get().strip().replace('$', '').replace('.', '').replace(',', '.')
        
        if not descripcion or not precio_str:
            DialogoPersonalizado.mostrar(
                'advertencia',
                'Campos Incompletos',
                "Por favor complete todos los campos obligatorios:\n\n" +
                "• Descripción\n" +
                "• Precio",
                self.ventana
            )
            return
        
        try:
            precio_float = float(precio_str)
            if precio_float < 0:
                DialogoPersonalizado.mostrar(
                    'advertencia',
                    'Precio Inválido',
                    "El precio no puede ser negativo.",
                    self.ventana
                )
                return
        except ValueError:
            DialogoPersonalizado.mostrar(
                'error',
                'Error de Formato',
                "El precio debe ser un número válido.\n\nEjemplos: 25, 99.99, 1500.50",
                self.ventana
            )
            return
        
        # Procesar imagen si cambió
        ruta_imagen_final = self.articulo_editando['imagen']
        
        if self.ruta_imagen_consulta != self.articulo_editando['imagen']:
            # Se seleccionó una nueva imagen
            if self.ruta_imagen_consulta:
                try:
                    carpeta_imagenes = os.path.join(os.path.dirname(__file__), "imagenes_articulos")
                    if not os.path.exists(carpeta_imagenes):
                        os.makedirs(carpeta_imagenes)
                    
                    extension = os.path.splitext(self.ruta_imagen_consulta)[1]
                    nombre_imagen = f"{descripcion.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{extension}"
                    ruta_destino = os.path.join(carpeta_imagenes, nombre_imagen)
                    
                    shutil.copy2(self.ruta_imagen_consulta, ruta_destino)
                    ruta_imagen_final = ruta_destino
                    
                except Exception as e:
                    print(f"Error al guardar nueva imagen: {e}")
        
        # Actualizar en base de datos
        datos = (descripcion, precio_float, ruta_imagen_final, self.articulo_editando['codigo'])
        self.articulo1.modificar(datos)
        
        # Actualizar variables
        self.articulo_editando['descripcion'] = descripcion
        self.articulo_editando['precio'] = precio_float
        self.articulo_editando['imagen'] = ruta_imagen_final
        
        self.articulo_actual = self.articulo_editando.copy()
        
        # Mostrar mensaje de éxito
        DialogoPersonalizado.mostrar(
            'exito',
            'Artículo Modificado',
            f"El artículo se ha actualizado exitosamente.\n\n" +
            f"🆔 Código: #{self.articulo_editando['codigo']}\n" +
            f"📝 Descripción: {descripcion}\n" +
            f"💰 Precio: {formatear_precio_cop(precio_float)}\n\n" +
            "Los cambios se han guardado en el inventario.",
            self.ventana,
            imagen_path=ruta_imagen_final
        )
        
        # Salir del modo edición
        self.modo_edicion = False
        
        # Restaurar campos a readonly
        self.entry_descripcion_consulta.config(state="readonly", relief=tk.FLAT, bd=0)
        self.entry_precio_consulta.config(state="readonly", relief=tk.FLAT, bd=0)
        
        # Actualizar precio con formato
        self.precio.set(formatear_precio_cop(precio_float))
        
        # Ocultar botón de cambiar imagen
        self.frame_btn_cambiar_imagen.pack_forget()
        
        # Restaurar botones normales
        self.btn_guardar_cambios.pack_forget()
        self.btn_cancelar_edicion.pack_forget()
        self.btn_modificar.pack(side=tk.LEFT, padx=5, ipadx=20, ipady=10)
        self.btn_generar_factura.pack(pady=(0, 10), ipadx=25, ipady=10)
    
    def _mostrar_mensaje_sin_imagen(self, mensaje):
        """Muestra un mensaje cuando no hay imagen disponible"""
        # Frame centrado verticalmente
        frame_centrado = tk.Frame(self.frame_imagen_display, bg="#F5F5F5")
        frame_centrado.pack(expand=True)
        
        # Contenedor del mensaje con borde sutil
        frame_mensaje = tk.Frame(frame_centrado, bg="#EEEEEE", relief=tk.GROOVE, bd=1)
        frame_mensaje.pack(pady=20, padx=15)
        
        # Icono grande
        tk.Label(
            frame_mensaje,
            text="🖼",
            font=("Segoe UI", 60),
            bg="#EEEEEE",
            fg="#9E9E9E"
        ).pack(pady=(35, 20))
        
        # Mensaje
        tk.Label(
            frame_mensaje,
            text=mensaje,
            font=("Segoe UI", 11),
            bg="#EEEEEE",
            fg="#616161",
            justify=tk.CENTER
        ).pack(padx=30, pady=(0, 35))
    
    def solicitar_datos_cliente(self):
        """Solicita los datos del cliente antes de generar la factura"""
        # Crear ventana modal para datos del cliente
        ventana_cliente = tk.Toplevel(self.ventana)
        ventana_cliente.title("Datos del Cliente")
        ventana_cliente.geometry("500x600")
        ventana_cliente.resizable(False, False)
        ventana_cliente.configure(bg="#ECF0F1")
        ventana_cliente.grab_set()
        
        # Centrar ventana
        ventana_cliente.update_idletasks()
        x = (ventana_cliente.winfo_screenwidth() // 2) - 250
        y = (ventana_cliente.winfo_screenheight() // 2) - 300
        ventana_cliente.geometry(f'500x600+{x}+{y}')
        
        # Variable para almacenar datos
        datos_cliente = {'cancelado': True}
        
        # Header
        header = tk.Frame(ventana_cliente, bg=self.color_primario)
        header.pack(fill=tk.X)
        
        tk.Label(
            header,
            text="👤 DATOS DEL CLIENTE",
            font=("Segoe UI", 16, "bold"),
            bg=self.color_primario,
            fg="white"
        ).pack(pady=20)
        
        # Contenedor principal
        contenedor = tk.Frame(ventana_cliente, bg="#ECF0F1")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Variables para los campos
        var_nombre = tk.StringVar()
        var_documento = tk.StringVar()
        var_telefono = tk.StringVar()
        var_correo = tk.StringVar()
        var_direccion = tk.StringVar()
        
        # Función para crear campo
        def crear_campo(parent, label, variable, icono):
            frame = tk.Frame(parent, bg="#ECF0F1")
            frame.pack(fill=tk.X, pady=(0, 15))
            
            tk.Label(
                frame,
                text=f"{icono} {label}",
                font=("Segoe UI", 10, "bold"),
                bg="#ECF0F1",
                fg=self.color_texto
            ).pack(anchor="w", pady=(0, 5))
            
            entry = tk.Entry(
                frame,
                textvariable=variable,
                font=("Segoe UI", 11),
                relief=tk.SOLID,
                bd=1,
                highlightthickness=2,
                highlightcolor=self.color_primario,
                highlightbackground="#BDC3C7"
            )
            entry.pack(fill=tk.X, ipady=8)
            return entry
        
        # Crear campos
        entry_nombre = crear_campo(contenedor, "Nombre Completo", var_nombre, "📝")
        entry_documento = crear_campo(contenedor, "Documento (DNI/RUC/CC)", var_documento, "🆔")
        entry_telefono = crear_campo(contenedor, "Teléfono", var_telefono, "📱")
        entry_correo = crear_campo(contenedor, "Correo Electrónico", var_correo, "📧")
        entry_direccion = crear_campo(contenedor, "Dirección", var_direccion, "🏠")
        
        # Foco en primer campo
        entry_nombre.focus()
        
        # Frame para botones
        frame_botones = tk.Frame(ventana_cliente, bg="#ECF0F1")
        frame_botones.pack(fill=tk.X, padx=30, pady=(10, 20))
        
        def validar_y_continuar():
            """Valida los datos y continúa con la factura"""
            nombre = var_nombre.get().strip()
            documento = var_documento.get().strip()
            telefono = var_telefono.get().strip()
            correo = var_correo.get().strip()
            direccion = var_direccion.get().strip()
            
            # Validar campos obligatorios
            if not nombre:
                DialogoPersonalizado.mostrar(
                    'advertencia',
                    'Campo Requerido',
                    'El nombre del cliente es obligatorio.',
                    ventana_cliente
                )
                entry_nombre.focus()
                return
            
            if not documento:
                DialogoPersonalizado.mostrar(
                    'advertencia',
                    'Campo Requerido',
                    'El documento del cliente es obligatorio.',
                    ventana_cliente
                )
                entry_documento.focus()
                return
            
            # Validar formato de correo si se proporciona
            if correo and '@' not in correo:
                DialogoPersonalizado.mostrar(
                    'advertencia',
                    'Correo Inválido',
                    'El formato del correo electrónico no es válido.',
                    ventana_cliente
                )
                entry_correo.focus()
                return
            
            # Guardar datos
            datos_cliente['cancelado'] = False
            datos_cliente['nombre'] = nombre
            datos_cliente['documento'] = documento
            datos_cliente['telefono'] = telefono if telefono else 'No proporcionado'
            datos_cliente['correo'] = correo if correo else 'No proporcionado'
            datos_cliente['direccion'] = direccion if direccion else 'No proporcionada'
            
            ventana_cliente.destroy()
        
        def cancelar():
            """Cancela el ingreso de datos"""
            ventana_cliente.destroy()
        
        # Botón Generar Factura
        btn_generar = tk.Button(
            frame_botones,
            text="✓ GENERAR FACTURA",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_primario,
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=validar_y_continuar,
            activebackground="#1E5A8E",
            activeforeground="white"
        )
        btn_generar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=12)
        
        btn_generar.bind("<Enter>", lambda e: btn_generar.config(bg="#1E5A8E"))
        btn_generar.bind("<Leave>", lambda e: btn_generar.config(bg=self.color_primario))
        
        # Botón Cancelar
        btn_cancelar = tk.Button(
            frame_botones,
            text="✗ CANCELAR",
            font=("Segoe UI", 11, "bold"),
            bg="#E74C3C",
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=cancelar,
            activebackground="#C0392B",
            activeforeground="white"
        )
        btn_cancelar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=12)
        
        btn_cancelar.bind("<Enter>", lambda e: btn_cancelar.config(bg="#C0392B"))
        btn_cancelar.bind("<Leave>", lambda e: btn_cancelar.config(bg="#E74C3C"))
        
        # Bind Enter para continuar
        ventana_cliente.bind('<Return>', lambda e: validar_y_continuar())
        ventana_cliente.bind('<Escape>', lambda e: cancelar())
        
        # Esperar a que se cierre la ventana
        ventana_cliente.wait_window()
        
        return None if datos_cliente['cancelado'] else datos_cliente
    
    def generar_factura(self):
        """Genera una ventana de factura para imprimir"""
        if not self.articulo_actual:
            return
        
        # Solicitar datos del cliente
        datos_cliente = self.solicitar_datos_cliente()
        
        # Si se canceló, no continuar
        if datos_cliente is None:
            return
        
        # Crear ventana de factura
        ventana_factura = tk.Toplevel(self.ventana)
        ventana_factura.title("Factura - Sistema de Inventario")
        ventana_factura.geometry("850x750")
        ventana_factura.resizable(False, False)
        ventana_factura.configure(bg="white")
        
        # Centrar ventana
        ventana_factura.update_idletasks()
        x = (ventana_factura.winfo_screenwidth() // 2) - 425
        y = (ventana_factura.winfo_screenheight() // 2) - 375
        ventana_factura.geometry(f'850x750+{x}+{y}')
        
        # Crear Canvas y Scrollbar
        canvas = tk.Canvas(ventana_factura, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(ventana_factura, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar canvas y scrollbar
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Habilitar scroll con rueda del mouse solo cuando el cursor está sobre el canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def _bind_mousewheel(event):
            canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        def _unbind_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")
        
        canvas.bind("<Enter>", _bind_mousewheel)
        canvas.bind("<Leave>", _unbind_mousewheel)
        
        # Desvincular al cerrar la ventana
        def on_close():
            canvas.unbind_all("<MouseWheel>")
            ventana_factura.destroy()
        
        ventana_factura.protocol("WM_DELETE_WINDOW", on_close)
        
        # Contenedor principal con padding
        contenedor = tk.Frame(scrollable_frame, bg="white")
        contenedor.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        
        # HEADER - Información de la empresa
        header = tk.Frame(contenedor, bg="#2C3E50", height=100)
        header.pack(fill=tk.X, pady=(0, 20))
        header.pack_propagate(False)
        
        label_empresa = tk.Label(
            header,
            text="📦 SISTEMA DE INVENTARIO",
            font=("Segoe UI", 22, "bold"),
            bg="#2C3E50",
            fg="white"
        )
        label_empresa.pack(pady=(15, 5))
        
        label_slogan = tk.Label(
            header,
            text="Gestión Profesional de Productos",
            font=("Segoe UI", 10),
            bg="#2C3E50",
            fg="#BDC3C7"
        )
        label_slogan.pack()
        
        # TÍTULO FACTURA
        label_titulo_factura = tk.Label(
            contenedor,
            text="FACTURA DE VENTA",
            font=("Segoe UI", 20, "bold"),
            bg="white",
            fg="#2C3E50"
        )
        label_titulo_factura.pack(pady=(10, 5))
        
        # Mensaje informativo
        mensaje_info = tk.Label(
            contenedor,
            text="Use los botones al final para Guardar como PDF o Imprimir",
            font=("Segoe UI", 9, "italic"),
            bg="white",
            fg="#7F8C8D"
        )
        mensaje_info.pack(pady=(0, 15))
        
        # Número de factura y fecha
        num_factura = random.randint(10000, 99999)
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        
        frame_info = tk.Frame(contenedor, bg="#ECF0F1")
        frame_info.pack(fill=tk.X, pady=15)
        
        info_izq = tk.Frame(frame_info, bg="#ECF0F1")
        info_izq.pack(side=tk.LEFT, padx=20, pady=15)
        
        tk.Label(
            info_izq,
            text=f"N° Factura: {num_factura}",
            font=("Segoe UI", 11, "bold"),
            bg="#ECF0F1",
            fg="#2C3E50"
        ).pack(anchor="w")
        
        tk.Label(
            info_izq,
            text=f"Fecha: {fecha_actual}",
            font=("Segoe UI", 10),
            bg="#ECF0F1",
            fg="#5D6D7E"
        ).pack(anchor="w", pady=(5, 0))
        
        info_der = tk.Frame(frame_info, bg="#ECF0F1")
        info_der.pack(side=tk.RIGHT, padx=20, pady=15)
        
        # Información del cliente
        tk.Label(
            info_der,
            text=f"Cliente: {datos_cliente['nombre']}",
            font=("Segoe UI", 10, "bold"),
            bg="#ECF0F1",
            fg="#2C3E50"
        ).pack(anchor="e")
        
        tk.Label(
            info_der,
            text=f"Doc: {datos_cliente['documento']}",
            font=("Segoe UI", 10),
            bg="#ECF0F1",
            fg="#5D6D7E"
        ).pack(anchor="e", pady=(3, 0))
        
        if datos_cliente['telefono'] != 'No proporcionado':
            tk.Label(
                info_der,
                text=f"Tel: {datos_cliente['telefono']}",
                font=("Segoe UI", 9),
                bg="#ECF0F1",
                fg="#5D6D7E"
            ).pack(anchor="e", pady=(2, 0))
        
        if datos_cliente['correo'] != 'No proporcionado':
            tk.Label(
                info_der,
                text=f"Email: {datos_cliente['correo']}",
                font=("Segoe UI", 9),
                bg="#ECF0F1",
                fg="#5D6D7E"
            ).pack(anchor="e", pady=(2, 0))
        
        if datos_cliente['direccion'] != 'No proporcionada':
            tk.Label(
                info_der,
                text=f"Dir: {datos_cliente['direccion']}",
                font=("Segoe UI", 9),
                bg="#ECF0F1",
                fg="#5D6D7E",
                wraplength=250,
                justify=tk.RIGHT
            ).pack(anchor="e", pady=(2, 0))
        
        # SEPARADOR
        tk.Frame(contenedor, bg="#BDC3C7", height=2).pack(fill=tk.X, pady=15)
        
        # DETALLE DEL ARTÍCULO
        tk.Label(
            contenedor,
            text="DETALLE DEL PRODUCTO",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#2C3E50"
        ).pack(anchor="w", pady=(10, 10))
        
        # Tabla de detalle
        frame_tabla = tk.Frame(contenedor, bg="white")
        frame_tabla.pack(fill=tk.X, pady=10)
        
        # Headers de la tabla
        headers = ["Código", "Descripción", "Cantidad", "Precio Unit.", "Total"]
        anchos = [80, 300, 100, 120, 120]
        
        frame_header = tk.Frame(frame_tabla, bg="#3498DB")
        frame_header.pack(fill=tk.X)
        
        for i, (header, ancho) in enumerate(zip(headers, anchos)):
            tk.Label(
                frame_header,
                text=header,
                font=("Segoe UI", 10, "bold"),
                bg="#3498DB",
                fg="white",
                width=ancho//8,
                anchor="center" if i != 1 else "w"
            ).pack(side=tk.LEFT, padx=5, pady=10)
        
        # Datos del artículo
        frame_datos = tk.Frame(frame_tabla, bg="#ECF0F1")
        frame_datos.pack(fill=tk.X)
        
        datos = [
            str(self.articulo_actual['codigo']),
            self.articulo_actual['descripcion'],
            "1",
            formatear_precio_cop(self.articulo_actual['precio']),
            formatear_precio_cop(self.articulo_actual['precio'])
        ]
        
        for i, (dato, ancho) in enumerate(zip(datos, anchos)):
            tk.Label(
                frame_datos,
                text=dato,
                font=("Segoe UI", 10),
                bg="#ECF0F1",
                fg="#2C3E50",
                width=ancho//8,
                anchor="center" if i != 1 else "w"
            ).pack(side=tk.LEFT, padx=5, pady=15)
        
        # SEPARADOR
        tk.Frame(contenedor, bg="#BDC3C7", height=2).pack(fill=tk.X, pady=20)
        
        # TOTALES
        frame_totales = tk.Frame(contenedor, bg="white")
        frame_totales.pack(fill=tk.X, pady=10)
        
        # Alinear a la derecha
        frame_totales_content = tk.Frame(frame_totales, bg="white")
        frame_totales_content.pack(side=tk.RIGHT)
        
        # Subtotal
        subtotal = self.articulo_actual['precio']
        
        frame_subtotal = tk.Frame(frame_totales_content, bg="white")
        frame_subtotal.pack(fill=tk.X, pady=5)
        
        tk.Label(
            frame_subtotal,
            text="Subtotal:",
            font=("Segoe UI", 11),
            bg="white",
            fg="#5D6D7E"
        ).pack(side=tk.LEFT, padx=(0, 30))
        
        tk.Label(
            frame_subtotal,
            text=formatear_precio_cop(subtotal),
            font=("Segoe UI", 11),
            bg="white",
            fg="#2C3E50",
            width=18,
            anchor="e"
        ).pack(side=tk.RIGHT)
        
        # IGV (18%)
        igv = subtotal * 0.18
        
        frame_igv = tk.Frame(frame_totales_content, bg="white")
        frame_igv.pack(fill=tk.X, pady=5)
        
        tk.Label(
            frame_igv,
            text="IGV (18%):",
            font=("Segoe UI", 11),
            bg="white",
            fg="#5D6D7E"
        ).pack(side=tk.LEFT, padx=(0, 30))
        
        tk.Label(
            frame_igv,
            text=formatear_precio_cop(igv),
            font=("Segoe UI", 11),
            bg="white",
            fg="#2C3E50",
            width=18,
            anchor="e"
        ).pack(side=tk.RIGHT)
        
        # Separador
        tk.Frame(frame_totales_content, bg="#3498DB", height=2).pack(fill=tk.X, pady=10)
        
        # Total
        total = subtotal + igv
        
        frame_total = tk.Frame(frame_totales_content, bg="#3498DB")
        frame_total.pack(fill=tk.X, pady=5)
        
        tk.Label(
            frame_total,
            text="TOTAL:",
            font=("Segoe UI", 14, "bold"),
            bg="#3498DB",
            fg="white"
        ).pack(side=tk.LEFT, padx=10, pady=8)
        
        tk.Label(
            frame_total,
            text=formatear_precio_cop(total),
            font=("Segoe UI", 14, "bold"),
            bg="#3498DB",
            fg="white",
            width=18,
            anchor="e"
        ).pack(side=tk.RIGHT, padx=10, pady=8)
        
        # FOOTER
        tk.Frame(contenedor, bg="#BDC3C7", height=1).pack(fill=tk.X, pady=20)
        
        tk.Label(
            contenedor,
            text="Gracias por su compra",
            font=("Segoe UI", 11, "italic"),
            bg="white",
            fg="#7F8C8D"
        ).pack(pady=(10, 5))
        
        tk.Label(
            contenedor,
            text="www.sistemainventario.com | contacto@sistemainventario.com",
            font=("Segoe UI", 9),
            bg="white",
            fg="#95A5A6"
        ).pack()
        
        # Separador visual antes de acciones
        tk.Frame(contenedor, bg="#3498DB", height=3).pack(fill=tk.X, pady=(30, 15))
        
        # Título de sección de acciones
        tk.Label(
            contenedor,
            text="ACCIONES DISPONIBLES",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#2C3E50"
        ).pack(pady=(0, 10))
        
        # BOTONES - Reorganizar verticalmente con descripciones
        frame_botones = tk.Frame(contenedor, bg="white")
        frame_botones.pack(pady=10, fill=tk.X)
        
        # Guardar datos de factura para uso posterior
        self.datos_factura = {
            'numero': num_factura,
            'fecha': fecha_actual,
            'subtotal': subtotal,
            'igv': igv,
            'total': total
        }
        
        # Frame para botones horizontales
        frame_btns_horizontal = tk.Frame(frame_botones, bg="white")
        frame_btns_horizontal.pack(pady=10)
        
        # Botón Guardar PDF con descripción
        frame_btn_pdf = tk.Frame(frame_btns_horizontal, bg="white")
        frame_btn_pdf.pack(side=tk.LEFT, padx=15)
        
        btn_pdf = tk.Button(
            frame_btn_pdf,
            text="📄 Guardar PDF",
            font=("Segoe UI", 12, "bold"),
            bg="#E74C3C",
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=lambda: self.generar_pdf_factura(),
            activebackground="#C0392B",
            activeforeground="white"
        )
        btn_pdf.pack(ipadx=25, ipady=10)
        
        tk.Label(
            frame_btn_pdf,
            text="Guardar como archivo para enviar",
            font=("Segoe UI", 8),
            bg="white",
            fg="#7F8C8D"
        ).pack(pady=(5, 0))
        
        # Efectos hover botón PDF
        btn_pdf.bind("<Enter>", lambda e: btn_pdf.config(bg="#C0392B"))
        btn_pdf.bind("<Leave>", lambda e: btn_pdf.config(bg="#E74C3C"))
        
        # Botón Imprimir con descripción
        frame_btn_imprimir = tk.Frame(frame_btns_horizontal, bg="white")
        frame_btn_imprimir.pack(side=tk.LEFT, padx=15)
        
        btn_imprimir = tk.Button(
            frame_btn_imprimir,
            text="🖨 Imprimir",
            font=("Segoe UI", 12, "bold"),
            bg="#27AE60",
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=lambda: self.imprimir_factura(ventana_factura),
            activebackground="#229954",
            activeforeground="white"
        )
        btn_imprimir.pack(ipadx=35, ipady=10)
        
        tk.Label(
            frame_btn_imprimir,
            text="Enviar directamente a impresora",
            font=("Segoe UI", 8),
            bg="white",
            fg="#7F8C8D"
        ).pack(pady=(5, 0))
        
        # Efectos hover botón Imprimir
        btn_imprimir.bind("<Enter>", lambda e: btn_imprimir.config(bg="#229954"))
        btn_imprimir.bind("<Leave>", lambda e: btn_imprimir.config(bg="#27AE60"))
        
        # Botón Cerrar con descripción
        frame_btn_cerrar = tk.Frame(frame_btns_horizontal, bg="white")
        frame_btn_cerrar.pack(side=tk.LEFT, padx=15)
        
        # Función para cerrar ventana
        def cerrar_factura():
            canvas.unbind_all("<MouseWheel>")
            ventana_factura.destroy()
        
        btn_cerrar = tk.Button(
            frame_btn_cerrar,
            text="✖ Cerrar",
            font=("Segoe UI", 12),
            bg="#95A5A6",
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=cerrar_factura,
            activebackground="#7F8C8D",
            activeforeground="white"
        )
        btn_cerrar.pack(ipadx=35, ipady=10)
        
        tk.Label(
            frame_btn_cerrar,
            text="Cerrar esta ventana",
            font=("Segoe UI", 8),
            bg="white",
            fg="#7F8C8D"
        ).pack(pady=(5, 0))
        
        # Efectos hover botón Cerrar
        btn_cerrar.bind("<Enter>", lambda e: btn_cerrar.config(bg="#7F8C8D"))
        btn_cerrar.bind("<Leave>", lambda e: btn_cerrar.config(bg="#95A5A6"))
        
        # Vincular también el evento de cierre de ventana
        ventana_factura.protocol("WM_DELETE_WINDOW", cerrar_factura)
    
    def generar_pdf_factura(self):
        """Genera un archivo HTML/PDF de la factura"""
        if not self.articulo_actual or not hasattr(self, 'datos_factura'):
            return
        
        # Solicitar ubicación para guardar
        archivo = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[
                ("Archivo HTML", "*.html"),
                ("Archivo PDF", "*.pdf"),
                ("Todos los archivos", "*.*")
            ],
            initialfile=f"Factura_{self.datos_factura['numero']}.html",
            title="Guardar Factura"
        )
        
        if not archivo:
            return
        
        # Generar contenido HTML de la factura
        html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Factura #{self.datos_factura['numero']}</title>
    <style>
        @media print {{
            .no-print {{ display: none; }}
            body {{ margin: 0; }}
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px;
            background-color: #f5f5f5;
        }}
        .factura {{
            background-color: white;
            padding: 40px;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }}
        .header {{
            background-color: #2C3E50;
            color: white;
            padding: 30px;
            text-align: center;
            margin: -40px -40px 30px -40px;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .header p {{
            margin: 5px 0 0 0;
            color: #BDC3C7;
        }}
        .titulo {{
            text-align: center;
            font-size: 24px;
            color: #2C3E50;
            margin: 20px 0;
            font-weight: bold;
        }}
        .info-box {{
            background-color: #ECF0F1;
            padding: 20px;
            margin: 20px 0;
            display: flex;
            justify-content: space-between;
        }}
        .info-item {{
            margin: 5px 0;
        }}
        .info-label {{
            font-weight: bold;
            color: #2C3E50;
        }}
        .separator {{
            border-top: 2px solid #BDC3C7;
            margin: 20px 0;
        }}
        .seccion-titulo {{
            font-size: 14px;
            font-weight: bold;
            color: #2C3E50;
            margin: 20px 0 10px 0;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th {{
            background-color: #3498DB;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }}
        td {{
            background-color: #ECF0F1;
            padding: 15px 12px;
            border-bottom: 1px solid #BDC3C7;
        }}
        .total-box {{
            margin: 30px 0 20px auto;
            width: 300px;
        }}
        .total-row {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            font-size: 14px;
        }}
        .total-final {{
            background-color: #3498DB;
            color: white;
            padding: 15px;
            font-size: 18px;
            font-weight: bold;
            margin-top: 10px;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #BDC3C7;
            color: #7F8C8D;
        }}
        .btn-imprimir {{
            background-color: #27AE60;
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            margin: 20px 0;
            display: block;
            width: 200px;
            margin-left: auto;
            margin-right: auto;
        }}
        .btn-imprimir:hover {{
            background-color: #229954;
        }}
        .text-right {{ text-align: right; }}
        .text-center {{ text-align: center; }}
    </style>
</head>
<body>
    <div class="factura">
        <div class="header">
            <h1>📦 SISTEMA DE INVENTARIO</h1>
            <p>Gestión Profesional de Productos</p>
        </div>
        
        <div class="titulo">FACTURA DE VENTA</div>
        
        <div class="info-box">
            <div>
                <div class="info-item">
                    <span class="info-label">N° Factura:</span> {self.datos_factura['numero']}
                </div>
                <div class="info-item">
                    <span class="info-label">Fecha:</span> {self.datos_factura['fecha']}
                </div>
            </div>
            <div style="text-align: right;">
                <div class="info-item">Cliente: General</div>
                <div class="info-item">RUC/DNI: ---</div>
            </div>
        </div>
        
        <div class="separator"></div>
        
        <div class="seccion-titulo">DETALLE DEL PRODUCTO</div>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 80px; text-align: center;">Código</th>
                    <th>Descripción</th>
                    <th style="width: 100px; text-align: center;">Cantidad</th>
                    <th style="width: 120px; text-align: right;">Precio Unit.</th>
                    <th style="width: 120px; text-align: right;">Total</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td class="text-center">{self.articulo_actual['codigo']}</td>
                    <td>{self.articulo_actual['descripcion']}</td>
                    <td class="text-center">1</td>
                    <td class="text-right">{formatear_precio_cop(self.articulo_actual['precio'])}</td>
                    <td class="text-right">{formatear_precio_cop(self.articulo_actual['precio'])}</td>
                </tr>
            </tbody>
        </table>
        
        <div class="separator"></div>
        
        <div class="total-box">
            <div class="total-row">
                <span>Subtotal:</span>
                <span>{formatear_precio_cop(self.datos_factura['subtotal'])}</span>
            </div>
            <div class="total-row">
                <span>IGV (18%):</span>
                <span>{formatear_precio_cop(self.datos_factura['igv'])}</span>
            </div>
            <div class="total-final">
                <div class="total-row">
                    <span>TOTAL:</span>
                    <span>{formatear_precio_cop(self.datos_factura['total'])}</span>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p style="font-style: italic; font-size: 14px;">Gracias por su compra</p>
            <p style="font-size: 12px;">www.sistemainventario.com | contacto@sistemainventario.com</p>
        </div>
        
        <button class="btn-imprimir no-print" onclick="window.print()">🖨 Imprimir Factura</button>
    </div>
</body>
</html>
"""
        
        try:
            # Guardar el archivo HTML
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            DialogoPersonalizado.mostrar(
                'exito',
                'Factura Guardada',
                f"La factura se ha guardado exitosamente.\n\n" +
                f"Ubicación: {os.path.basename(archivo)}\n\n" +
                "Puede abrir el archivo para imprimirlo\n" +
                "o guardarlo como PDF desde su navegador.",
                self.ventana
            )
            
            # Preguntar si desea abrir el archivo
            if mb.askyesno("Abrir Factura", "¿Desea abrir la factura ahora?"):
                self.abrir_archivo(archivo)
                
        except Exception as e:
            DialogoPersonalizado.mostrar(
                'error',
                'Error al Guardar',
                f"No se pudo guardar la factura.\n\nError: {str(e)}",
                self.ventana
            )
    
    def abrir_archivo(self, ruta):
        """Abre un archivo con la aplicación predeterminada"""
        try:
            if os.name == 'nt':  # Windows
                os.startfile(ruta)
            elif os.name == 'posix':  # Linux/Mac
                subprocess.call(['xdg-open', ruta])
        except Exception as e:
            print(f"Error al abrir archivo: {e}")
    
    def imprimir_factura(self, ventana):
        """Genera e imprime la factura directamente"""
        if not self.articulo_actual or not hasattr(self, 'datos_factura'):
            return
        
        # Crear archivo temporal
        temp_file = os.path.join(os.path.expanduser("~"), "Desktop", f"Factura_{self.datos_factura['numero']}_temp.html")
        
        # Usar el mismo contenido HTML
        html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Factura #{self.datos_factura['numero']}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px;
        }}
        .header {{
            background-color: #2C3E50;
            color: white;
            padding: 30px;
            text-align: center;
            margin-bottom: 30px;
        }}
        .header h1 {{ margin: 0; font-size: 28px; }}
        .header p {{ margin: 5px 0 0 0; color: #BDC3C7; }}
        .titulo {{
            text-align: center;
            font-size: 24px;
            color: #2C3E50;
            margin: 20px 0;
            font-weight: bold;
        }}
        .info-box {{
            background-color: #ECF0F1;
            padding: 20px;
            margin: 20px 0;
            display: flex;
            justify-content: space-between;
        }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th {{
            background-color: #3498DB;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        td {{
            background-color: #ECF0F1;
            padding: 15px 12px;
            border-bottom: 1px solid #BDC3C7;
        }}
        .total-box {{ margin: 30px 0 20px auto; width: 300px; }}
        .total-row {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
        }}
        .total-final {{
            background-color: #3498DB;
            color: white;
            padding: 15px;
            font-size: 18px;
            font-weight: bold;
            margin-top: 10px;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #BDC3C7;
            color: #7F8C8D;
        }}
        .text-right {{ text-align: right; }}
        .text-center {{ text-align: center; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📦 SISTEMA DE INVENTARIO</h1>
        <p>Gestión Profesional de Productos</p>
    </div>
    
    <div class="titulo">FACTURA DE VENTA</div>
    
    <div class="info-box">
        <div>
            <div><strong>N° Factura:</strong> {self.datos_factura['numero']}</div>
            <div><strong>Fecha:</strong> {self.datos_factura['fecha']}</div>
        </div>
        <div style="text-align: right;">
            <div>Cliente: General</div>
            <div>RUC/DNI: ---</div>
        </div>
    </div>
    
    <h3>DETALLE DEL PRODUCTO</h3>
    
    <table>
        <thead>
            <tr>
                <th class="text-center">Código</th>
                <th>Descripción</th>
                <th class="text-center">Cantidad</th>
                <th class="text-right">Precio Unit.</th>
                <th class="text-right">Total</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td class="text-center">{self.articulo_actual['codigo']}</td>
                <td>{self.articulo_actual['descripcion']}</td>
                <td class="text-center">1</td>
                <td class="text-right">{formatear_precio_cop(self.articulo_actual['precio'])}</td>
                <td class="text-right">{formatear_precio_cop(self.articulo_actual['precio'])}</td>
            </tr>
        </tbody>
    </table>
    
    <div class="total-box">
        <div class="total-row">
            <span>Subtotal:</span>
            <span>{formatear_precio_cop(self.datos_factura['subtotal'])}</span>
        </div>
        <div class="total-row">
            <span>IGV (18%):</span>
            <span>{formatear_precio_cop(self.datos_factura['igv'])}</span>
        </div>
        <div class="total-final">
            <div class="total-row">
                <span>TOTAL:</span>
                <span>{formatear_precio_cop(self.datos_factura['total'])}</span>
            </div>
        </div>
    </div>
    
    <div class="footer">
        <p style="font-style: italic;">Gracias por su compra</p>
        <p style="font-size: 12px;">www.sistemainventario.com | contacto@sistemainventario.com</p>
    </div>
    
    <script>
        window.onload = function() {{
            window.print();
        }};
    </script>
</body>
</html>
"""
        
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Abrir el archivo (se abrirá en el navegador y se imprimirá automáticamente)
            self.abrir_archivo(temp_file)
            
            DialogoPersonalizado.mostrar(
                'exito',
                'Enviado a Imprimir',
                "La factura se ha abierto en su navegador.\n\n" +
                "Se abrirá automáticamente el diálogo de impresión.\n\n" +
                f"Si no se abre, busque el archivo en su Escritorio:\n{os.path.basename(temp_file)}",
                ventana
            )
            
        except Exception as e:
            DialogoPersonalizado.mostrar(
                'error',
                'Error al Imprimir',
                f"No se pudo preparar la factura para imprimir.\n\nError: {str(e)}",
                ventana
            )
    
    def mostrar_listado(self):
        """Muestra el listado completo de artículos"""
        self.limpiar_contenido()
        
        # Header
        header_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        header_container.pack(fill=tk.X, padx=30, pady=(20, 15))
        
        label_titulo = tk.Label(
            header_container,
            text="📋 Listado Completo de Artículos",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w")
        
        label_desc = tk.Label(
            header_container,
            text="Seleccione un artículo para ver su imagen y detalles",
            font=("Segoe UI", 10),
            bg=self.color_fondo,
            fg="#7F8C8D"
        )
        label_desc.pack(anchor="w", pady=(5, 0))
        
        # Container principal con dos columnas
        main_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        
        # COLUMNA IZQUIERDA - Tabla (70%)
        frame_tabla_container = tk.Frame(main_container, bg=self.color_card, relief=tk.RAISED, bd=1)
        frame_tabla_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Header de la tabla
        header_tabla = tk.Frame(frame_tabla_container, bg=self.color_secundario)
        header_tabla.pack(fill=tk.X)
        
        tk.Label(
            header_tabla,
            text="📊 TABLA DE ARTÍCULOS",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_secundario,
            fg="white"
        ).pack(side=tk.LEFT, padx=15, pady=10)
        
        # Botón actualizar
        btn_actualizar = tk.Button(
            header_tabla,
            text="🔄 Actualizar",
            font=("Segoe UI", 9, "bold"),
            bg="#229954",
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=self.actualizar_tabla,
            activebackground="#1E8449",
            activeforeground="white"
        )
        btn_actualizar.pack(side=tk.RIGHT, padx=15, pady=8, ipadx=12, ipady=4)
        
        btn_actualizar.bind("<Enter>", lambda e: btn_actualizar.config(bg="#1E8449"))
        btn_actualizar.bind("<Leave>", lambda e: btn_actualizar.config(bg="#229954"))
        
        # Crear tabla
        self.crear_tabla_articulos(frame_tabla_container)
        
        # COLUMNA DERECHA - Vista previa (30%)
        frame_preview_container = tk.Frame(main_container, bg=self.color_card, relief=tk.RAISED, bd=1, width=320)
        frame_preview_container.pack(side=tk.LEFT, fill=tk.BOTH, padx=(10, 0))
        frame_preview_container.pack_propagate(False)
        
        # Header del preview
        header_preview = tk.Frame(frame_preview_container, bg="#6A1B9A")
        header_preview.pack(fill=tk.X)
        
        tk.Label(
            header_preview,
            text="🖼 VISTA PREVIA",
            font=("Segoe UI", 11, "bold"),
            bg="#6A1B9A",
            fg="white"
        ).pack(pady=10)
        
        # Área de preview
        self.frame_preview_listado = tk.Frame(frame_preview_container, bg="white")
        self.frame_preview_listado.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Mensaje inicial
        self._mostrar_mensaje_preview("Seleccione un artículo\nde la tabla")
    
    def mostrar_reporte(self):
        """Muestra la vista de reportes de inventario"""
        self.limpiar_contenido()
        
        # Título principal
        header_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        header_container.pack(fill=tk.X, padx=30, pady=(20, 15))
        
        label_titulo = tk.Label(
            header_container,
            text="📊 Reportes de Inventario",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w")
        
        # Card principal
        card_reporte = tk.Frame(self.frame_contenido, bg=self.color_card, relief=tk.RAISED, bd=1)
        card_reporte.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        
        # Header del card
        header_card = tk.Frame(card_reporte, bg=self.color_primario)
        header_card.pack(fill=tk.X)
        
        tk.Label(
            header_card,
            text="📈 REPORTE COMPLETO DEL INVENTARIO",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_primario,
            fg="white"
        ).pack(pady=12)
        
        # Frame para botones de exportación
        frame_botones_export = tk.Frame(card_reporte, bg=self.color_card)
        frame_botones_export.pack(fill=tk.X, padx=30, pady=20)
        
        # Título de sección
        tk.Label(
            frame_botones_export,
            text="Exportar Reporte",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg=self.color_texto
        ).pack(anchor="w", pady=(0, 10))
        
        # Contenedor de botones con sombra
        btn_export_shadow = tk.Frame(frame_botones_export, bg="#BDBDBD")
        btn_export_shadow.pack(fill=tk.X)
        
        btn_export_container = tk.Frame(btn_export_shadow, bg="#FFFFFF", relief=tk.RAISED, bd=2)
        btn_export_container.pack(fill=tk.X, padx=(0, 2), pady=(0, 2))
        
        frame_btns = tk.Frame(btn_export_container, bg="#FFFFFF")
        frame_btns.pack(padx=15, pady=15)
        
        # Botón PDF
        btn_pdf_shadow = tk.Frame(frame_btns, bg="#C62828")
        btn_pdf_shadow.pack(side=tk.LEFT, padx=10)
        
        btn_pdf = tk.Button(
            btn_pdf_shadow,
            text="📄 EXPORTAR A PDF",
            font=("Segoe UI", 11, "bold"),
            bg="#E53935",
            fg="white",
            relief=tk.RAISED,
            bd=2,
            cursor="hand2",
            command=self.exportar_reporte_pdf,
            activebackground="#C62828",
            activeforeground="white"
        )
        btn_pdf.pack(ipadx=30, ipady=12)
        
        btn_pdf.bind("<Enter>", lambda e: btn_pdf.config(bg="#C62828"))
        btn_pdf.bind("<Leave>", lambda e: btn_pdf.config(bg="#E53935"))
        
        # Botón Excel
        btn_excel_shadow = tk.Frame(frame_btns, bg="#2E7D32")
        btn_excel_shadow.pack(side=tk.LEFT, padx=10)
        
        btn_excel = tk.Button(
            btn_excel_shadow,
            text="📊 EXPORTAR A EXCEL",
            font=("Segoe UI", 11, "bold"),
            bg="#43A047",
            fg="white",
            relief=tk.RAISED,
            bd=2,
            cursor="hand2",
            command=self.exportar_reporte_excel,
            activebackground="#2E7D32",
            activeforeground="white"
        )
        btn_excel.pack(ipadx=30, ipady=12)
        
        btn_excel.bind("<Enter>", lambda e: btn_excel.config(bg="#2E7D32"))
        btn_excel.bind("<Leave>", lambda e: btn_excel.config(bg="#43A047"))
        
        # Separador
        tk.Frame(card_reporte, bg="#E0E0E0", height=1).pack(fill=tk.X, padx=30, pady=10)
        
        # Título de tabla
        tk.Label(
            card_reporte,
            text="Vista Previa de Datos",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg=self.color_texto
        ).pack(anchor="w", padx=30, pady=(10, 5))
        
        # Frame para tabla con scroll
        frame_tabla_container = tk.Frame(card_reporte, bg=self.color_card)
        frame_tabla_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(frame_tabla_container, orient="vertical")
        scroll_x = ttk.Scrollbar(frame_tabla_container, orient="horizontal")
        
        # Tabla
        self.tree_reporte = ttk.Treeview(
            frame_tabla_container,
            columns=("codigo", "descripcion", "precio", "imagen"),
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set,
            height=12
        )
        
        scroll_y.config(command=self.tree_reporte.yview)
        scroll_x.config(command=self.tree_reporte.xview)
        
        # Configurar columnas
        self.tree_reporte.heading("codigo", text="Código")
        self.tree_reporte.heading("descripcion", text="Descripción")
        self.tree_reporte.heading("precio", text="Precio")
        self.tree_reporte.heading("imagen", text="Estado Imagen")
        
        self.tree_reporte.column("codigo", width=100, anchor="center")
        self.tree_reporte.column("descripcion", width=350, anchor="w")
        self.tree_reporte.column("precio", width=150, anchor="e")
        self.tree_reporte.column("imagen", width=150, anchor="center")
        
        # Estilo alternado de filas
        self.tree_reporte.tag_configure('oddrow', background='#F8F9FA')
        self.tree_reporte.tag_configure('evenrow', background='white')
        
        # Posicionar elementos
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree_reporte.pack(fill=tk.BOTH, expand=True)
        
        # Cargar datos
        self.actualizar_tabla_reporte()
        
        # Información de resumen
        frame_resumen = tk.Frame(card_reporte, bg="#E8F5E9", relief=tk.RIDGE, bd=1)
        frame_resumen.pack(fill=tk.X, padx=30, pady=(10, 20))
        
        resumen_content = tk.Frame(frame_resumen, bg="#E8F5E9")
        resumen_content.pack(padx=20, pady=15)
        
        # Obtener estadísticas
        articulos_list = self.articulo1.recuperar_todos()
        total_articulos = len(articulos_list)
        valor_total = sum(articulo[2] for articulo in articulos_list)
        articulos_con_imagen = sum(1 for art in articulos_list if len(art) > 3 and art[3] and os.path.exists(art[3]))
        
        tk.Label(
            resumen_content,
            text=f"📦 Total de Artículos: {total_articulos}  |  💰 Valor Total Inventario: {formatear_precio_cop(valor_total)}  |  🖼 Con Imagen: {articulos_con_imagen}",
            font=("Segoe UI", 10, "bold"),
            bg="#E8F5E9",
            fg="#1B5E20"
        ).pack()
    
    def actualizar_tabla_reporte(self):
        """Actualiza los datos de la tabla de reporte"""
        # Limpiar tabla
        for item in self.tree_reporte.get_children():
            self.tree_reporte.delete(item)
        
        # Obtener datos
        articulos_list = self.articulo1.recuperar_todos()
        
        # Insertar datos con estilo alternado
        for index, articulo in enumerate(articulos_list):
            # Verificar si tiene imagen
            tiene_imagen = articulo[3] if len(articulo) > 3 and articulo[3] else None
            
            if tiene_imagen and os.path.exists(tiene_imagen):
                estado_imagen = "✓ Con imagen"
            else:
                estado_imagen = "✗ Sin imagen"
            
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            
            self.tree_reporte.insert("", tk.END, values=(
                articulo[0],
                articulo[1],
                formatear_precio_cop(articulo[2]),
                estado_imagen
            ), tags=(tag,))
    
    def exportar_reporte_pdf(self):
        """Exporta el reporte de inventario a PDF"""
        try:
            # Obtener datos
            articulos_list = self.articulo1.recuperar_todos()
            
            if not articulos_list:
                DialogoPersonalizado.mostrar(
                    'info',
                    'Sin Datos',
                    'No hay artículos en el inventario para generar el reporte.',
                    self.ventana
                )
                return
            
            # Seleccionar ubicación para guardar
            archivo = filedialog.asksaveasfilename(
                defaultextension=".html",
                filetypes=[("HTML", "*.html"), ("Todos los archivos", "*.*")],
                initialfile=f"Reporte_Inventario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            )
            
            if not archivo:
                return
            
            # Calcular totales
            total_articulos = len(articulos_list)
            valor_total = sum(articulo[2] for articulo in articulos_list)
            articulos_con_imagen = sum(1 for art in articulos_list if len(art) > 3 and art[3] and os.path.exists(art[3]))
            
            # Generar HTML
            html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte de Inventario</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 40px;
            background: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 3px solid #2C3E50;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            color: #2C3E50;
            margin: 0;
            font-size: 32px;
        }}
        .header p {{
            color: #7F8C8D;
            margin: 10px 0 0 0;
            font-size: 14px;
        }}
        .stats {{
            display: flex;
            justify-content: space-around;
            margin: 30px 0;
            gap: 20px;
        }}
        .stat-card {{
            flex: 1;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        .stat-card.green {{
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }}
        .stat-card.blue {{
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        }}
        .stat-card h3 {{
            margin: 0 0 10px 0;
            font-size: 16px;
            opacity: 0.9;
        }}
        .stat-card p {{
            margin: 0;
            font-size: 28px;
            font-weight: bold;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th {{
            background: #2C3E50;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 12px 15px;
            border-bottom: 1px solid #ecf0f1;
        }}
        tr:nth-child(even) {{
            background: #f8f9fa;
        }}
        tr:hover {{
            background: #e8f5e9;
        }}
        .text-right {{
            text-align: right;
        }}
        .text-center {{
            text-align: center;
        }}
        .badge {{
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
        }}
        .badge-success {{
            background: #d4edda;
            color: #155724;
        }}
        .badge-danger {{
            background: #f8d7da;
            color: #721c24;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #ecf0f1;
            text-align: center;
            color: #7f8c8d;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 REPORTE DE INVENTARIO</h1>
            <p>Generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M:%S')}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <h3>📦 Total de Artículos</h3>
                <p>{total_articulos}</p>
            </div>
            <div class="stat-card green">
                <h3>💰 Valor Total</h3>
                <p>{formatear_precio_cop(valor_total)}</p>
            </div>
            <div class="stat-card blue">
                <h3>🖼 Con Imagen</h3>
                <p>{articulos_con_imagen}</p>
            </div>
        </div>
        
        <table>
            <thead>
                <tr>
                    <th class="text-center">Código</th>
                    <th>Descripción</th>
                    <th class="text-right">Precio Unitario</th>
                    <th class="text-center">Estado Imagen</th>
                </tr>
            </thead>
            <tbody>
"""
            
            # Agregar filas de datos
            for articulo in articulos_list:
                tiene_imagen = articulo[3] if len(articulo) > 3 and articulo[3] else None
                
                if tiene_imagen and os.path.exists(tiene_imagen):
                    badge = '<span class="badge badge-success">✓ Con imagen</span>'
                else:
                    badge = '<span class="badge badge-danger">✗ Sin imagen</span>'
                
                html_content += f"""
                <tr>
                    <td class="text-center">{articulo[0]}</td>
                    <td>{articulo[1]}</td>
                    <td class="text-right">{formatear_precio_cop(articulo[2])}</td>
                    <td class="text-center">{badge}</td>
                </tr>
"""
            
            html_content += f"""
            </tbody>
        </table>
        
        <div class="footer">
            <p><strong>Sistema de Gestión de Inventario</strong></p>
            <p>Este reporte contiene información confidencial del inventario</p>
        </div>
    </div>
</body>
</html>
"""
            
            # Guardar archivo HTML
            with open(archivo, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Abrir el archivo generado
            os.startfile(archivo)
            
            DialogoPersonalizado.mostrar(
                'exito',
                'Reporte Generado',
                f'El reporte se ha exportado exitosamente.\n\nArchivo: {os.path.basename(archivo)}\n\nEl archivo se ha abierto automáticamente.',
                self.ventana
            )
            
        except Exception as e:
            DialogoPersonalizado.mostrar(
                'error',
                'Error al Exportar',
                f'No se pudo generar el reporte PDF.\n\nError: {str(e)}',
                self.ventana
            )
    
    def exportar_reporte_excel(self):
        """Exporta el reporte de inventario a Excel con imágenes"""
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter
            from openpyxl.drawing.image import Image as XLImage
        except ImportError:
            DialogoPersonalizado.mostrar(
                'error',
                'Librería No Instalada',
                'Para exportar a Excel necesitas instalar la librería openpyxl.\n\n'
                'Ejecuta en la terminal: pip install openpyxl',
                self.ventana
            )
            return
        
        try:
            # Obtener datos
            articulos_list = self.articulo1.recuperar_todos()
            
            if not articulos_list:
                DialogoPersonalizado.mostrar(
                    'info',
                    'Sin Datos',
                    'No hay artículos en el inventario para generar el reporte.',
                    self.ventana
                )
                return
            
            # Seleccionar ubicación para guardar
            archivo = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx"), ("Todos los archivos", "*.*")],
                initialfile=f"Inventario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            )
            
            if not archivo:
                return
            
            # Crear libro de Excel
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Inventario"
            
            # Estilos
            header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            title_font = Font(bold=True, size=16, color="2C3E50")
            border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
            
            # Título
            ws.merge_cells('A1:E1')
            ws['A1'] = '📊 REPORTE DE INVENTARIO'
            ws['A1'].font = title_font
            ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[1].height = 30
            
            # Fecha
            ws.merge_cells('A2:E2')
            ws['A2'] = f"Generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M:%S')}"
            ws['A2'].alignment = Alignment(horizontal='center')
            ws['A2'].font = Font(size=10, color="7F8C8D")
            
            # Estadísticas
            total_articulos = len(articulos_list)
            valor_total = sum(articulo[2] for articulo in articulos_list)
            articulos_con_imagen = sum(1 for art in articulos_list if len(art) > 3 and art[3] and os.path.exists(art[3]))
            
            ws['A4'] = 'Total de Artículos:'
            ws['B4'] = total_articulos
            ws['A4'].font = Font(bold=True)
            
            ws['A5'] = 'Valor Total Inventario:'
            ws['B5'] = formatear_precio_cop(valor_total)
            ws['A5'].font = Font(bold=True)
            
            ws['A6'] = 'Artículos con Imagen:'
            ws['B6'] = articulos_con_imagen
            ws['A6'].font = Font(bold=True)
            
            # Encabezados de tabla (ahora con columna de imagen)
            headers = ['Imagen', 'Código', 'Descripción', 'Precio Unitario', 'Estado']
            header_row = 8
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=header_row, column=col)
                cell.value = header
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = border
            
            ws.row_dimensions[header_row].height = 25
            
            # Datos
            for row_idx, articulo in enumerate(articulos_list, header_row + 1):
                # Altura de fila para la imagen (80 puntos = aprox 106 píxeles)
                ws.row_dimensions[row_idx].height = 80
                
                # Columna 1: Imagen
                tiene_imagen = articulo[3] if len(articulo) > 3 and articulo[3] else None
                
                if tiene_imagen and os.path.exists(tiene_imagen):
                    try:
                        # Abrir y redimensionar imagen
                        img = Image.open(tiene_imagen)
                        img.thumbnail((100, 100), Image.Resampling.LANCZOS)
                        
                        # Crear archivo temporal para la miniatura
                        nombre_base, extension = os.path.splitext(os.path.basename(tiene_imagen))
                        temp_dir = tempfile.gettempdir()
                        img_temp_path = os.path.join(temp_dir, f"{nombre_base}_thumb_{row_idx}{extension}")
                        
                        # Guardar miniatura temporal
                        img.save(img_temp_path)
                        
                        # Insertar imagen en Excel
                        excel_img = XLImage(img_temp_path)
                        excel_img.width = 100
                        excel_img.height = 100
                        
                        # Posicionar imagen en la celda
                        ws.add_image(excel_img, f'A{row_idx}')
                        
                        # Eliminar archivo temporal
                        try:
                            os.remove(img_temp_path)
                        except:
                            pass
                    except Exception as e:
                        print(f"Error al insertar imagen: {e}")
                        # Si falla, poner texto
                        cell = ws.cell(row=row_idx, column=1)
                        cell.value = "❌"
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                        cell.border = border
                else:
                    # Sin imagen
                    cell = ws.cell(row=row_idx, column=1)
                    cell.value = "Sin imagen"
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.border = border
                    cell.fill = PatternFill(start_color="F5F5F5", end_color="F5F5F5", fill_type="solid")
                
                # Columna 2: Código
                cell = ws.cell(row=row_idx, column=2)
                cell.value = articulo[0]
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = border
                
                # Columna 3: Descripción
                cell = ws.cell(row=row_idx, column=3)
                cell.value = articulo[1]
                cell.alignment = Alignment(vertical='center')
                cell.border = border
                
                # Columna 4: Precio
                cell = ws.cell(row=row_idx, column=4)
                cell.value = formatear_precio_cop(articulo[2])
                cell.alignment = Alignment(horizontal='right', vertical='center')
                cell.border = border
                
                # Columna 5: Estado imagen
                cell = ws.cell(row=row_idx, column=5)
                
                if tiene_imagen and os.path.exists(tiene_imagen):
                    cell.value = '✓ Con imagen'
                    cell.fill = PatternFill(start_color="D4EDDA", end_color="D4EDDA", fill_type="solid")
                    cell.font = Font(color="155724", bold=True)
                else:
                    cell.value = '✗ Sin imagen'
                    cell.fill = PatternFill(start_color="F8D7DA", end_color="F8D7DA", fill_type="solid")
                    cell.font = Font(color="721C24", bold=True)
                
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = border
                
                # Alternar color de fila (sin afectar imagen y estado)
                if row_idx % 2 == 0:
                    for col in [2, 3, 4]:  # Solo código, descripción y precio
                        ws.cell(row=row_idx, column=col).fill = PatternFill(
                            start_color="F8F9FA",
                            end_color="F8F9FA",
                            fill_type="solid"
                        )
            
            # Ajustar anchos de columna
            ws.column_dimensions['A'].width = 15  # Imagen
            ws.column_dimensions['B'].width = 12  # Código
            ws.column_dimensions['C'].width = 50  # Descripción
            ws.column_dimensions['D'].width = 20  # Precio
            ws.column_dimensions['E'].width = 15  # Estado
            
            # Guardar archivo
            wb.save(archivo)
            
            # Abrir el archivo generado
            os.startfile(archivo)
            
            DialogoPersonalizado.mostrar(
                'exito',
                'Reporte Exportado',
                f'El reporte se ha exportado exitosamente a Excel.\n\nArchivo: {os.path.basename(archivo)}\n\n✓ Incluye imágenes de los artículos\n✓ El archivo se ha abierto automáticamente.',
                self.ventana
            )
            
        except Exception as e:
            DialogoPersonalizado.mostrar(
                'error',
                'Error al Exportar',
                f'No se pudo generar el reporte Excel.\n\nError: {str(e)}',
                self.ventana
            )


# Ejecutar la aplicación
if __name__ == "__main__":
    # Si se ejecuta directamente (sin login), usa valores por defecto
    app = DashboardArticulos(nombre_usuario="Usuario", rol_usuario="Empleado")
