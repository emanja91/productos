"""
Dashboard de Administrador - Gestión de Usuarios del Sistema
Permite crear, visualizar y administrar usuarios con diferentes roles
"""

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox as mb
import mysql.connector
from mysql.connector import Error
import re
import time
from datetime import datetime, timedelta


class DashboardAdministrador:
    """Dashboard principal para administración de usuarios"""
    
    def __init__(self, nombre_admin="Administrador", rol_admin="administrador", sistema_auth=None, primer_ingreso=False):
        """
        Inicializa el dashboard de administración
        
        Args:
            nombre_admin (str): Nombre del administrador que inició sesión
            rol_admin (str): Rol del usuario (debe ser administrador)
            sistema_auth: Instancia del sistema de autenticación
            primer_ingreso (bool): True si es el primer ingreso del usuario
        """
        self.nombre_admin = nombre_admin
        self.rol_admin = rol_admin
        self.sistema_auth = sistema_auth
        self.primer_ingreso = primer_ingreso
        
        # ========== CONFIGURACIÓN DE TIMEOUT DE SEGURIDAD ==========
        self.TIEMPO_TIMEOUT = 300  # 5 minutos en segundos (300)
        self.TIEMPO_ADVERTENCIA = 30  # Advertir 30 segundos antes
        self.ultima_actividad = time.time()
        self.timer_timeout = None
        self.ventana_advertencia_mostrada = False
        # ==========================================================
        
        # Verificar que el usuario tenga rol de administrador
        if rol_admin.lower() != "administrador":
            mb.showerror(
                "Acceso Denegado",
                "Solo los administradores pueden acceder a esta sección."
            )
            return
        
        # Configuración de base de datos
        self.bd_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'inventario'
        }
        
        # Configuración de la ventana principal
        self.ventana = tk.Tk()
        self.ventana.title("Panel de Administración - Gestión de Usuarios")
        self.ventana.geometry("1200x700")
        self.ventana.state('zoomed')
        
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
        self.color_morado = "#8E24AA"        # Morado
        
        self.ventana.configure(bg=self.color_fondo)
        
        # Variables
        self.vista_actual = None
        
        # Crear la interfaz
        self.crear_interfaz()
        self.mostrar_dashboard_principal()
        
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
            text="👥 PANEL DE ADMINISTRACIÓN",
            font=("Segoe UI", 20, "bold"),
            bg=self.color_primario,
            fg="white"
        )
        label_titulo.pack(side=tk.LEFT, padx=30, pady=15)
        
        # Frame para información del usuario (derecha del header)
        frame_usuario = tk.Frame(self.frame_header, bg=self.color_primario)
        frame_usuario.pack(side=tk.RIGHT, padx=30)
        
        # Nombre del administrador
        label_usuario = tk.Label(
            frame_usuario,
            text=f"👤 {self.nombre_admin}",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_primario,
            fg="white"
        )
        label_usuario.pack(anchor="e")
        
        # Rol del usuario
        label_rol = tk.Label(
            frame_usuario,
            text=f"🔑 {self.rol_admin.capitalize()}",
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
            font=("Segoe UI", 12, "bold"),
            bg=self.color_sidebar,
            fg="white"
        )
        label_menu.pack(pady=(20, 10))
        
        tk.Frame(self.frame_sidebar, bg="#BDC3C7", height=1).pack(fill=tk.X, padx=20)
        
        # Botones del menú
        self.crear_boton_menu("📊 Dashboard", self.mostrar_dashboard_principal)
        self.crear_boton_menu("➕ Nuevo Usuario", self.mostrar_formulario_usuario)
        self.crear_boton_menu("📋 Listar Usuarios", self.mostrar_lista_usuarios)
        
        # Separador
        tk.Frame(self.frame_sidebar, bg=self.color_sidebar).pack(fill=tk.BOTH, expand=True)
        
        tk.Frame(self.frame_sidebar, bg="#BDC3C7", height=1).pack(fill=tk.X, padx=20, pady=10)
        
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
            anchor="w",
            padx=20,
            activebackground="#C0392B",
            activeforeground="white",
            bd=0
        )
        btn_salir.pack(fill=tk.X, pady=(5, 15), padx=10, ipady=12)
        
        btn_salir.bind("<Enter>", lambda e: btn_salir.config(bg="#C0392B"))
        btn_salir.bind("<Leave>", lambda e: btn_salir.config(bg=self.color_acento))
        
        # ÁREA DE CONTENIDO - Frame principal
        self.frame_contenido = tk.Frame(self.ventana, bg=self.color_fondo)
        self.frame_contenido.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    def crear_boton_menu(self, texto, comando):
        """Crea un botón para el menú lateral"""
        boton = tk.Button(
            self.frame_sidebar,
            text=texto,
            font=("Segoe UI", 11),
            bg=self.color_sidebar,
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=comando,
            anchor="w",
            padx=20,
            activebackground="#2C3E50",
            activeforeground="white",
            bd=0
        )
        boton.pack(fill=tk.X, pady=2, padx=10, ipady=12)
        
        # Efectos hover
        def on_enter(e):
            boton.config(bg="#2C3E50")
        
        def on_leave(e):
            boton.config(bg=self.color_sidebar)
        
        boton.bind("<Enter>", on_enter)
        boton.bind("<Leave>", on_leave)
        
        return boton
    
    def limpiar_contenido(self):
        """Limpia el contenido del frame principal"""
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
    
    def mostrar_dashboard_principal(self):
        """Muestra el dashboard principal con estadísticas"""
        self.limpiar_contenido()
        
        # Título de la sección
        label_titulo = tk.Label(
            self.frame_contenido,
            text="Dashboard - Resumen de Usuarios",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w", padx=30, pady=(20, 10))
        
        # Frame para las cards de estadísticas
        frame_stats = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        frame_stats.pack(fill=tk.X, padx=15, pady=10)
        
        # Obtener estadísticas de usuarios
        stats = self.obtener_estadisticas()
        
        # Cards de estadísticas
        self.crear_card(frame_stats, "Total Usuarios", str(stats['total']), self.color_secundario, "👥")
        self.crear_card(frame_stats, "Administradores", str(stats['administradores']), self.color_acento, "👑")
        self.crear_card(frame_stats, "Empleados", str(stats['empleados']), self.color_exito, "👨‍💼")
        self.crear_card(frame_stats, "Clientes", str(stats['clientes']), self.color_warning, "🛒")
        
        # Información adicional
        frame_info = tk.Frame(self.frame_contenido, bg=self.color_card)
        frame_info.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        label_info_titulo = tk.Label(
            frame_info,
            text="ℹ️ Información del Sistema",
            font=("Segoe UI", 14, "bold"),
            bg=self.color_card,
            fg=self.color_texto
        )
        label_info_titulo.pack(anchor="w", padx=20, pady=(20, 10))
        
        tk.Frame(frame_info, bg="#BDC3C7", height=1).pack(fill=tk.X, padx=20)
        
        info_text = """
        
Este panel permite administrar los usuarios del sistema de inventario.

🔐 Roles disponibles:
  • Administrador: Acceso completo al sistema
  • Empleado: Acceso a funciones operativas
  • Cliente: Acceso limitado a consultas

📝 Funcionalidades:
  • Crear nuevos usuarios con credenciales seguras
  • Asignar roles específicos a cada usuario
  • Visualizar lista completa de usuarios registrados
  • Gestionar credenciales de acceso

⚠️ Seguridad:
  • Las contraseñas por defecto (123456) deben cambiarse en el primer ingreso
  • Se recomienda usar contraseñas seguras
  • Los administradores tienen acceso a todas las funciones
        """
        
        label_info_desc = tk.Label(
            frame_info,
            text=info_text,
            font=("Segoe UI", 10),
            bg=self.color_card,
            fg="#7F8C8D",
            justify=tk.LEFT
        )
        label_info_desc.pack(anchor="w", padx=40, pady=20)
    
    def crear_card(self, parent, titulo, valor, color, icono="📊"):
        """Crea una card de estadística"""
        card = tk.Frame(parent, bg=color, relief=tk.RAISED, bd=2)
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Icono
        label_icono = tk.Label(
            card,
            text=icono,
            font=("Segoe UI", 30),
            bg=color,
            fg="white"
        )
        label_icono.pack(pady=(15, 5))
        
        # Valor
        label_valor = tk.Label(
            card,
            text=valor,
            font=("Segoe UI", 24, "bold"),
            bg=color,
            fg="white"
        )
        label_valor.pack()
        
        # Título
        label_titulo = tk.Label(
            card,
            text=titulo,
            font=("Segoe UI", 11),
            bg=color,
            fg="white"
        )
        label_titulo.pack(pady=(5, 15))
    
    def mostrar_formulario_usuario(self):
        """Muestra el formulario para crear nuevos usuarios"""
        self.limpiar_contenido()
        
        # Header con título
        header_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        header_container.pack(fill=tk.X, padx=30, pady=(20, 15))
        
        label_titulo = tk.Label(
            header_container,
            text="➕ Crear Nuevo Usuario",
            font=("Segoe UI", 20, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w")
        
        label_desc = tk.Label(
            header_container,
            text="Complete el formulario para registrar un nuevo usuario en el sistema",
            font=("Segoe UI", 11),
            bg=self.color_fondo,
            fg="#7F8C8D"
        )
        label_desc.pack(anchor="w", pady=(5, 0))
        
        # Container principal con dos columnas
        main_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        
        # ============= COLUMNA IZQUIERDA: FORMULARIO =============
        columna_izquierda = tk.Frame(main_container, bg=self.color_fondo)
        columna_izquierda.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        # Card del formulario
        card_form = tk.Frame(columna_izquierda, bg=self.color_card, relief=tk.RAISED, bd=2)
        card_form.pack(fill=tk.BOTH, expand=True)
        
        # Header de la card con gradiente
        header_form = tk.Frame(card_form, bg=self.color_secundario, height=60)
        header_form.pack(fill=tk.X)
        header_form.pack_propagate(False)
        
        tk.Label(
            header_form,
            text="📝 DATOS DEL USUARIO",
            font=("Segoe UI", 14, "bold"),
            bg=self.color_secundario,
            fg="white"
        ).pack(expand=True)
        
        # Scroll para el formulario
        container_scroll = tk.Frame(card_form, bg=self.color_card)
        container_scroll.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(container_scroll, bg=self.color_card, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container_scroll, orient="vertical", command=canvas.yview)
        frame_form_content = tk.Frame(canvas, bg=self.color_card)
        
        frame_form_content.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=frame_form_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Contenido del formulario con padding
        form_content = tk.Frame(frame_form_content, bg=self.color_card)
        form_content.pack(fill=tk.BOTH, padx=25, pady=25)
        
        # === INFORMACIÓN PERSONAL ===
        tk.Label(
            form_content,
            text="👤 INFORMACIÓN PERSONAL",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg=self.color_primario
        ).pack(anchor="w", pady=(0, 15))
        
        # Card para Nombre
        card_nombre = tk.Frame(form_content, bg="#E3F2FD", relief=tk.GROOVE, bd=2)
        card_nombre.pack(fill=tk.X, pady=(0, 12))
        
        frame_nombre_inner = tk.Frame(card_nombre, bg="#E3F2FD")
        frame_nombre_inner.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_nombre_inner,
            text="Nombre *",
            font=("Segoe UI", 9, "bold"),
            bg="#E3F2FD",
            fg="#1565C0"
        ).pack(anchor="w")
        
        self.nombre_var = tk.StringVar()
        self.nombre_var.trace_add('write', lambda *args: self.actualizar_preview())
        
        entry_nombre = tk.Entry(
            frame_nombre_inner,
            textvariable=self.nombre_var,
            font=("Segoe UI", 13),
            relief=tk.FLAT,
            bd=0,
            bg="white",
            fg=self.color_texto,
            insertbackground=self.color_secundario
        )
        entry_nombre.pack(fill=tk.X, ipady=10, pady=(5, 0))
        entry_nombre.focus()
        
        tk.Frame(frame_nombre_inner, bg=self.color_secundario, height=2).pack(fill=tk.X, pady=(2, 0))
        
        # Card para Apellido
        card_apellido = tk.Frame(form_content, bg="#E8F5E9", relief=tk.GROOVE, bd=2)
        card_apellido.pack(fill=tk.X, pady=(0, 12))
        
        frame_apellido_inner = tk.Frame(card_apellido, bg="#E8F5E9")
        frame_apellido_inner.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_apellido_inner,
            text="Apellido *",
            font=("Segoe UI", 9, "bold"),
            bg="#E8F5E9",
            fg="#2E7D32"
        ).pack(anchor="w")
        
        self.apellido_var = tk.StringVar()
        self.apellido_var.trace_add('write', lambda *args: self.actualizar_preview())
        
        entry_apellido = tk.Entry(
            frame_apellido_inner,
            textvariable=self.apellido_var,
            font=("Segoe UI", 13),
            relief=tk.FLAT,
            bd=0,
            bg="white",
            fg=self.color_texto,
            insertbackground=self.color_exito
        )
        entry_apellido.pack(fill=tk.X, ipady=10, pady=(5, 0))
        
        tk.Frame(frame_apellido_inner, bg=self.color_exito, height=2).pack(fill=tk.X, pady=(2, 0))
        
        # Separador con estilo
        tk.Frame(form_content, bg="#BDC3C7", height=2).pack(fill=tk.X, pady=20)
        
        # === CREDENCIALES DE ACCESO ===
        tk.Label(
            form_content,
            text="🔐 CREDENCIALES DE ACCESO",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg=self.color_primario
        ).pack(anchor="w", pady=(0, 15))
        
        # Card para Usuario
        card_usuario = tk.Frame(form_content, bg="#F3E5F5", relief=tk.GROOVE, bd=2)
        card_usuario.pack(fill=tk.X, pady=(0, 12))
        
        frame_usuario_inner = tk.Frame(card_usuario, bg="#F3E5F5")
        frame_usuario_inner.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_usuario_inner,
            text="Nombre de Usuario *",
            font=("Segoe UI", 9, "bold"),
            bg="#F3E5F5",
            fg="#6A1B9A"
        ).pack(anchor="w")
        
        tk.Label(
            frame_usuario_inner,
            text="Solo letras, números y guión bajo (sin espacios)",
            font=("Segoe UI", 7, "italic"),
            bg="#F3E5F5",
            fg="#9C27B0"
        ).pack(anchor="w")
        
        self.usuario_var = tk.StringVar()
        self.usuario_var.trace_add('write', lambda *args: self.actualizar_preview())
        
        entry_usuario = tk.Entry(
            frame_usuario_inner,
            textvariable=self.usuario_var,
            font=("Segoe UI", 13, "bold"),
            relief=tk.FLAT,
            bd=0,
            bg="white",
            fg="#6A1B9A",
            insertbackground=self.color_morado
        )
        entry_usuario.pack(fill=tk.X, ipady=10, pady=(5, 0))
        
        tk.Frame(frame_usuario_inner, bg=self.color_morado, height=2).pack(fill=tk.X, pady=(2, 0))
        
        # Card para Contraseña
        card_clave = tk.Frame(form_content, bg="#FFEBEE", relief=tk.GROOVE, bd=2)
        card_clave.pack(fill=tk.X, pady=(0, 12))
        
        frame_clave_inner = tk.Frame(card_clave, bg="#FFEBEE")
        frame_clave_inner.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_clave_inner,
            text="Contraseña *",
            font=("Segoe UI", 9, "bold"),
            bg="#FFEBEE",
            fg="#C62828"
        ).pack(anchor="w")
        
        tk.Label(
            frame_clave_inner,
            text="⚠️ Por defecto: 123456 (se debe cambiar en el primer ingreso)",
            font=("Segoe UI", 7, "italic"),
            bg="#FFEBEE",
            fg="#D32F2F"
        ).pack(anchor="w")
        
        self.clave_var = tk.StringVar()
        self.clave_var.set("123456")
        
        entry_clave = tk.Entry(
            frame_clave_inner,
            textvariable=self.clave_var,
            font=("Segoe UI", 13),
            relief=tk.FLAT,
            bd=0,
            bg="white",
            fg=self.color_texto,
            show="●",
            insertbackground=self.color_acento
        )
        entry_clave.pack(fill=tk.X, ipady=10, pady=(5, 0))
        
        tk.Frame(frame_clave_inner, bg=self.color_acento, height=2).pack(fill=tk.X, pady=(2, 0))
        
        # Separador con estilo
        tk.Frame(form_content, bg="#BDC3C7", height=2).pack(fill=tk.X, pady=20)
        
        # === ROL DEL USUARIO ===
        tk.Label(
            form_content,
            text="👔 ROL Y PERMISOS",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_card,
            fg=self.color_primario
        ).pack(anchor="w", pady=(0, 15))
        
        # Card para Rol
        card_rol = tk.Frame(form_content, bg="#FFF3E0", relief=tk.GROOVE, bd=2)
        card_rol.pack(fill=tk.X, pady=(0, 12))
        
        frame_rol_inner = tk.Frame(card_rol, bg="#FFF3E0")
        frame_rol_inner.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            frame_rol_inner,
            text="Seleccione el Rol *",
            font=("Segoe UI", 9, "bold"),
            bg="#FFF3E0",
            fg="#E65100"
        ).pack(anchor="w")
        
        self.rol_var = tk.StringVar()
        self.rol_var.trace_add('write', lambda *args: self.actualizar_preview())
        
        # Frame para los radio buttons con estilo
        frame_roles = tk.Frame(frame_rol_inner, bg="white", relief=tk.FLAT, bd=0)
        frame_roles.pack(fill=tk.X, pady=(8, 0))
        
        # Estilo para radio buttons
        roles_info = [
            ("cliente", "🛒 Cliente", "#FF9800", "Acceso limitado a consultas"),
            ("empleado", "👨‍💼 Empleado", "#4CAF50", "Operaciones de inventario"),
            ("administrador", "👑 Administrador", "#E91E63", "Acceso completo al sistema")
        ]
        
        for valor, texto, color, desc in roles_info:
            rb_frame = tk.Frame(frame_roles, bg="white", relief=tk.RAISED, bd=1)
            rb_frame.pack(fill=tk.X, pady=3)
            
            rb_inner = tk.Frame(rb_frame, bg="white")
            rb_inner.pack(fill=tk.X, padx=10, pady=8)
            
            rb = tk.Radiobutton(
                rb_inner,
                text=texto,
                variable=self.rol_var,
                value=valor,
                font=("Segoe UI", 11, "bold"),
                bg="white",
                fg=color,
                activebackground="white",
                selectcolor=color,
                cursor="hand2"
            )
            rb.pack(anchor="w")
            
            tk.Label(
                rb_inner,
                text=desc,
                font=("Segoe UI", 8),
                bg="white",
                fg="#7F8C8D"
            ).pack(anchor="w", padx=(25, 0))
        
        self.rol_var.set("cliente")  # Por defecto
        
        # === BOTONES ===
        frame_botones = tk.Frame(form_content, bg=self.color_card)
        frame_botones.pack(pady=(25, 10))
        
        # Botón Crear Usuario con efecto
        btn_crear = tk.Button(
            frame_botones,
            text="✓  CREAR USUARIO",
            font=("Segoe UI", 13, "bold"),
            bg=self.color_exito,
            fg="white",
            relief=tk.RAISED,
            bd=3,
            cursor="hand2",
            command=self.crear_usuario,
            activebackground="#229954",
            activeforeground="white"
        )
        btn_crear.pack(side=tk.LEFT, padx=8, ipadx=35, ipady=15)
        
        btn_crear.bind("<Enter>", lambda e: btn_crear.config(bg="#229954", bd=5))
        btn_crear.bind("<Leave>", lambda e: btn_crear.config(bg=self.color_exito, bd=3))
        
        # Botón Limpiar
        def limpiar_formulario():
            self.nombre_var.set("")
            self.apellido_var.set("")
            self.usuario_var.set("")
            self.clave_var.set("123456")
            self.rol_var.set("cliente")
            entry_nombre.focus()
        
        btn_limpiar = tk.Button(
            frame_botones,
            text="🗑  LIMPIAR",
            font=("Segoe UI", 12),
            bg="#95A5A6",
            fg="white",
            relief=tk.RAISED,
            bd=3,
            cursor="hand2",
            command=limpiar_formulario,
            activebackground="#7F8C8D",
            activeforeground="white"
        )
        btn_limpiar.pack(side=tk.LEFT, padx=8, ipadx=30, ipady=15)
        
        btn_limpiar.bind("<Enter>", lambda e: btn_limpiar.config(bg="#7F8C8D", bd=5))
        btn_limpiar.bind("<Leave>", lambda e: btn_limpiar.config(bg="#95A5A6", bd=3))
        
        # ============= COLUMNA DERECHA: VISTA PREVIA =============
        columna_derecha = tk.Frame(main_container, bg=self.color_fondo, width=350)
        columna_derecha.pack(side=tk.LEFT, fill=tk.Y)
        columna_derecha.pack_propagate(False)
        
        # Card de vista previa
        card_preview = tk.Frame(columna_derecha, bg=self.color_card, relief=tk.RAISED, bd=2)
        card_preview.pack(fill=tk.BOTH, expand=True)
        
        # Header de vista previa
        header_preview = tk.Frame(card_preview, bg=self.color_morado, height=60)
        header_preview.pack(fill=tk.X)
        header_preview.pack_propagate(False)
        
        tk.Label(
            header_preview,
            text="👁 VISTA PREVIA",
            font=("Segoe UI", 14, "bold"),
            bg=self.color_morado,
            fg="white"
        ).pack(expand=True)
        
        # Contenido de la vista previa
        preview_content = tk.Frame(card_preview, bg=self.color_card)
        preview_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=25)
        
        # Avatar grande
        self.label_avatar = tk.Label(
            preview_content,
            text="👤",
            font=("Segoe UI", 80),
            bg=self.color_card,
            fg=self.color_secundario
        )
        self.label_avatar.pack(pady=(10, 20))
        
        # Nombre completo
        self.label_nombre_preview = tk.Label(
            preview_content,
            text="Nombre Completo",
            font=("Segoe UI", 16, "bold"),
            bg=self.color_card,
            fg=self.color_primario,
            wraplength=300
        )
        self.label_nombre_preview.pack()
        
        # Usuario
        frame_usuario_preview = tk.Frame(preview_content, bg="#F5F5F5", relief=tk.GROOVE, bd=2)
        frame_usuario_preview.pack(fill=tk.X, pady=(15, 10))
        
        tk.Label(
            frame_usuario_preview,
            text="Usuario",
            font=("Segoe UI", 8, "bold"),
            bg="#F5F5F5",
            fg="#7F8C8D"
        ).pack(pady=(8, 2))
        
        self.label_usuario_preview = tk.Label(
            frame_usuario_preview,
            text="usuario123",
            font=("Segoe UI", 13, "bold"),
            bg="#F5F5F5",
            fg=self.color_morado
        )
        self.label_usuario_preview.pack(pady=(0, 8))
        
        # Rol
        self.frame_rol_preview = tk.Frame(preview_content, bg="#E3F2FD", relief=tk.GROOVE, bd=2)
        self.frame_rol_preview.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            self.frame_rol_preview,
            text="Rol asignado",
            font=("Segoe UI", 8, "bold"),
            bg="#E3F2FD",
            fg="#7F8C8D"
        ).pack(pady=(8, 2))
        
        self.label_rol_preview = tk.Label(
            self.frame_rol_preview,
            text="🛒 Cliente",
            font=("Segoe UI", 12, "bold"),
            bg="#E3F2FD",
            fg=self.color_secundario
        )
        self.label_rol_preview.pack(pady=(0, 8))
        
        # Info adicional
        frame_info = tk.Frame(preview_content, bg="#FFFDE7", relief=tk.FLAT, bd=1)
        frame_info.pack(fill=tk.X, pady=(15, 0))
        
        info_text = "ℹ️ Este usuario podrá\nacceder al sistema con\nlas credenciales\nproporcionadas."
        
        tk.Label(
            frame_info,
            text=info_text,
            font=("Segoe UI", 9),
            bg="#FFFDE7",
            fg="#F57C00",
            justify=tk.CENTER
        ).pack(pady=15)
        
        # Actualizar vista previa inicial
        self.actualizar_preview()
    
    def actualizar_preview(self):
        """Actualiza la vista previa del usuario en tiempo real"""
        try:
            # Actualizar nombre
            nombre = self.nombre_var.get().strip()
            apellido = self.apellido_var.get().strip()
            
            if nombre and apellido:
                nombre_completo = f"{nombre} {apellido}"
            elif nombre:
                nombre_completo = nombre
            elif apellido:
                nombre_completo = apellido
            else:
                nombre_completo = "Nombre Completo"
            
            self.label_nombre_preview.config(text=nombre_completo)
            
            # Actualizar usuario
            usuario = self.usuario_var.get().strip()
            if usuario:
                self.label_usuario_preview.config(text=usuario)
            else:
                self.label_usuario_preview.config(text="usuario123")
            
            # Actualizar rol y colores
            rol = self.rol_var.get()
            if rol == "administrador":
                self.label_rol_preview.config(text="👑 Administrador", fg="#E91E63")
                self.frame_rol_preview.config(bg="#FCE4EC")
                self.label_rol_preview.config(bg="#FCE4EC")
                self.label_avatar.config(fg="#E91E63")
            elif rol == "empleado":
                self.label_rol_preview.config(text="👨‍💼 Empleado", fg="#4CAF50")
                self.frame_rol_preview.config(bg="#E8F5E9")
                self.label_rol_preview.config(bg="#E8F5E9")
                self.label_avatar.config(fg="#4CAF50")
            else:  # cliente
                self.label_rol_preview.config(text="🛒 Cliente", fg=self.color_secundario)
                self.frame_rol_preview.config(bg="#E3F2FD")
                self.label_rol_preview.config(bg="#E3F2FD")
                self.label_avatar.config(fg=self.color_secundario)
                
        except:
            pass  # Si hay error, no hacer nada
    
    def crear_usuario(self):
        """Crea un nuevo usuario en la base de datos"""
        # Obtener valores
        nombre = self.nombre_var.get().strip()
        apellido = self.apellido_var.get().strip()
        usuario = self.usuario_var.get().strip()
        clave = self.clave_var.get().strip()
        rol = self.rol_var.get()
        
        # Validaciones
        if not nombre or not apellido or not usuario or not clave:
            mb.showwarning(
                "Campos Incompletos",
                "Por favor complete todos los campos del formulario."
            )
            return
        
        # Validar nombre de usuario (sin espacios, caracteres especiales)
        if not re.match(r'^[a-zA-Z0-9_]+$', usuario):
            mb.showwarning(
                "Usuario Inválido",
                "El nombre de usuario solo puede contener letras, números y guión bajo.\n\n" +
                "No se permiten espacios ni caracteres especiales."
            )
            return
        
        # Validar longitud de contraseña
        if len(clave) < 4:
            mb.showwarning(
                "Contraseña Débil",
                "La contraseña debe tener al menos 4 caracteres."
            )
            return
        
        # Confirmar creación
        confirmacion = mb.askyesno(
            "Confirmar Creación",
            f"¿Crear nuevo usuario con los siguientes datos?\n\n" +
            f"Nombre: {nombre} {apellido}\n" +
            f"Usuario: {usuario}\n" +
            f"Rol: {rol.capitalize()}\n\n" +
            f"El usuario podrá acceder al sistema con las credenciales proporcionadas."
        )
        
        if not confirmacion:
            return
        
        # Intentar crear usuario en BD
        conexion = None
        try:
            # Conectar a la base de datos
            conexion = mysql.connector.connect(**self.bd_config)
            cursor = conexion.cursor()
            
            # Verificar si el usuario ya existe
            sql_verificar = "SELECT usuario FROM usuarios WHERE usuario = %s"
            cursor.execute(sql_verificar, (usuario,))
            
            if cursor.fetchone():
                mb.showerror(
                    "Usuario Existente",
                    f"El nombre de usuario '{usuario}' ya está registrado en el sistema.\n\n" +
                    "Por favor elija otro nombre de usuario."
                )
                return
            
            # Insertar nuevo usuario
            sql_insertar = """
                INSERT INTO usuarios (nombre, apellido, usuario, clave, rol)
                VALUES (%s, %s, %s, %s, %s)
            """
            
            cursor.execute(sql_insertar, (nombre, apellido, usuario, clave, rol))
            conexion.commit()
            
            mb.showinfo(
                "✓ Usuario Creado",
                f"El usuario '{usuario}' ha sido creado exitosamente.\n\n" +
                f"Nombre: {nombre} {apellido}\n" +
                f"Rol: {rol.capitalize()}\n\n" +
                f"Credenciales de acceso:\n" +
                f"Usuario: {usuario}\n" +
                f"Contraseña: {clave}"
            )
            
            # Limpiar formulario y resetear vista previa
            self.nombre_var.set("")
            self.apellido_var.set("")
            self.usuario_var.set("")
            self.clave_var.set("123456")
            self.rol_var.set("cliente")
            self.actualizar_preview()
            
        except Error as e:
            error_msg = str(e)
            if "Duplicate entry" in error_msg:
                mb.showerror(
                    "Error de Duplicado",
                    f"El usuario '{usuario}' ya existe en el sistema."
                )
            else:
                mb.showerror(
                    "Error de Base de Datos",
                    f"No se pudo crear el usuario.\n\nError: {error_msg}"
                )
        
        finally:
            if conexion is not None and conexion.is_connected():
                cursor.close()
                conexion.close()
    
    def mostrar_lista_usuarios(self):
        """Muestra la lista completa de usuarios registrados"""
        self.limpiar_contenido()
        
        # Header
        header_container = tk.Frame(self.frame_contenido, bg=self.color_fondo)
        header_container.pack(fill=tk.X, padx=30, pady=(20, 15))
        
        label_titulo = tk.Label(
            header_container,
            text="📋 Lista de Usuarios del Sistema",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto
        )
        label_titulo.pack(anchor="w")
        
        label_desc = tk.Label(
            header_container,
            text="Visualice todos los usuarios registrados en el sistema",
            font=("Segoe UI", 10),
            bg=self.color_fondo,
            fg="#7F8C8D"
        )
        label_desc.pack(anchor="w", pady=(5, 0))
        
        # Card con tabla
        card_tabla = tk.Frame(self.frame_contenido, bg=self.color_card, relief=tk.RAISED, bd=1)
        card_tabla.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 20))
        
        # Header de la card
        header_tabla = tk.Frame(card_tabla, bg=self.color_secundario)
        header_tabla.pack(fill=tk.X)
        
        tk.Label(
            header_tabla,
            text="👥 USUARIOS REGISTRADOS",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_secundario,
            fg="white"
        ).pack(pady=12)
        
        # Frame para tabla
        frame_tabla = tk.Frame(card_tabla, bg=self.color_card)
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(frame_tabla, orient=tk.HORIZONTAL)
        
        # Treeview
        self.tree_usuarios = ttk.Treeview(
            frame_tabla,
            columns=("ID", "Nombre", "Apellido", "Usuario", "Rol"),
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set,
            height=20
        )
        
        scroll_y.config(command=self.tree_usuarios.yview)
        scroll_x.config(command=self.tree_usuarios.xview)
        
        # Configurar columnas
        self.tree_usuarios.heading("ID", text="ID")
        self.tree_usuarios.heading("Nombre", text="Nombre")
        self.tree_usuarios.heading("Apellido", text="Apellido")
        self.tree_usuarios.heading("Usuario", text="Usuario")
        self.tree_usuarios.heading("Rol", text="Rol")
        
        self.tree_usuarios.column("ID", width=60, anchor="center")
        self.tree_usuarios.column("Nombre", width=200, anchor="w")
        self.tree_usuarios.column("Apellido", width=200, anchor="w")
        self.tree_usuarios.column("Usuario", width=180, anchor="w")
        self.tree_usuarios.column("Rol", width=150, anchor="center")
        
        # Posicionar elementos
        self.tree_usuarios.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)
        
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
        
        # Cargar datos
        self.cargar_usuarios()
    
    def cargar_usuarios(self):
        """Carga los usuarios desde la base de datos"""
        # Limpiar tabla
        for item in self.tree_usuarios.get_children():
            self.tree_usuarios.delete(item)
        
        conexion = None
        try:
            # Conectar a la base de datos
            conexion = mysql.connector.connect(**self.bd_config)
            cursor = conexion.cursor()
            
            # Consultar usuarios (sin mostrar contraseñas)
            sql = "SELECT Id_usuarios, nombre, apellido, usuario, rol FROM usuarios ORDER BY Id_usuarios"
            cursor.execute(sql)
            usuarios = cursor.fetchall()
            
            # Insertar en la tabla
            for usuario in usuarios:
                # Formatear rol con emoji
                rol = usuario[4]
                if rol == "administrador":
                    rol_display = "👑 Administrador"
                elif rol == "empleado":
                    rol_display = "👨‍💼 Empleado"
                else:
                    rol_display = "🛒 Cliente"
                
                self.tree_usuarios.insert("", tk.END, values=(
                    usuario[0],
                    usuario[1],
                    usuario[2],
                    usuario[3],
                    rol_display
                ))
            
        except Error as e:
            mb.showerror(
                "Error de Base de Datos",
                f"No se pudo cargar la lista de usuarios.\n\nError: {str(e)}"
            )
        
        finally:
            if conexion is not None and conexion.is_connected():
                cursor.close()
                conexion.close()
    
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
    
    def obtener_estadisticas(self):
        """Obtiene estadísticas de usuarios de la BD"""
        stats = {
            'total': 0,
            'administradores': 0,
            'empleados': 0,
            'clientes': 0
        }
        
        conexion = None
        try:
            conexion = mysql.connector.connect(**self.bd_config)
            cursor = conexion.cursor()
            
            # Total de usuarios
            cursor.execute("SELECT COUNT(*) FROM usuarios")
            stats['total'] = cursor.fetchone()[0]
            
            # Administradores
            cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol = 'administrador'")
            stats['administradores'] = cursor.fetchone()[0]
            
            # Empleados
            cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol = 'empleado'")
            stats['empleados'] = cursor.fetchone()[0]
            
            # Clientes
            cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol = 'cliente'")
            stats['clientes'] = cursor.fetchone()[0]
            
        except Error as e:
            print(f"Error al obtener estadísticas: {e}")
        
        finally:
            if conexion is not None and conexion.is_connected():
                cursor.close()
                conexion.close()
        
        return stats


# ==============================================================================
# EJECUTAR LA APLICACIÓN
# ==============================================================================
if __name__ == "__main__":
    # Ejemplo de uso
    # En producción, estos datos vendrían del login
    app = DashboardAdministrador(
        nombre_admin="Juan Pérez",
        rol_admin="administrador"
    )
