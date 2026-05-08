import tkinter as tk
from tkinter import messagebox as mb
from tkinter import ttk
import sesion  # Importar el módulo de sesión


class VentanaCambiarClave:
    """Ventana para cambiar la contraseña en el primer ingreso"""
    
    def __init__(self, parent, sistema_auth, callback_exito):
        """
        Inicializa la ventana de cambio de contraseña
        
        Args:
            parent: Ventana padre (puede ser None)
            sistema_auth: Instancia del sistema de autenticación
            callback_exito: Función a ejecutar cuando se cambia la clave exitosamente
        """
        self.sistema_auth = sistema_auth
        self.callback_exito = callback_exito
        
        # Crear ventana
        self.ventana = tk.Toplevel(parent) if parent else tk.Tk()
        self.ventana.title("Cambio de Contraseña Obligatorio")
        self.ventana.geometry("450x550")
        self.ventana.resizable(False, False)
        self.ventana.grab_set()  # Modal
        
        # Colores
        self.color_primario = "#2C3E50"
        self.color_secundario = "#3498DB"
        self.color_acento = "#E74C3C"
        self.color_exito = "#27AE60"
        self.color_fondo = "#ECF0F1"
        self.color_warning = "#F39C12"
        self.color_texto = "#2C3E50"
        
        self.ventana.configure(bg=self.color_fondo)
        self.centrar_ventana()
        self.crear_interfaz()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho_ventana = 450
        alto_ventana = 550
        ancho_pantalla = self.ventana.winfo_screenwidth()
        alto_pantalla = self.ventana.winfo_screenheight()
        x = (ancho_pantalla // 2) - (ancho_ventana // 2)
        y = (alto_pantalla // 2) - (alto_ventana // 2)
        self.ventana.geometry(f'{ancho_ventana}x{alto_ventana}+{x}+{y}')
    
    def crear_interfaz(self):
        """Crea la interfaz de cambio de contraseña"""
        
        # Header de advertencia
        frame_header = tk.Frame(self.ventana, bg=self.color_warning, height=100)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)
        
        label_icono = tk.Label(
            frame_header,
            text="⚠️",
            font=("Segoe UI", 40),
            bg=self.color_warning,
            fg="white"
        )
        label_icono.pack(pady=10)
        
        label_titulo = tk.Label(
            frame_header,
            text="CAMBIO DE CONTRASEÑA REQUERIDO",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_warning,
            fg="white"
        )
        label_titulo.pack()
        
        # Frame principal
        frame_form = tk.Frame(self.ventana, bg=self.color_fondo)
        frame_form.pack(expand=True, fill=tk.BOTH, padx=40, pady=30)
        
        # Mensaje informativo
        label_mensaje = tk.Label(
            frame_form,
            text="Por seguridad, debe cambiar su contraseña\nantes de continuar.",
            font=("Segoe UI", 10),
            bg=self.color_fondo,
            fg=self.color_texto,
            justify=tk.CENTER
        )
        label_mensaje.pack(pady=(0, 20))
        
        # Contraseña actual
        label_actual = tk.Label(
            frame_form,
            text="Contraseña Actual",
            font=("Segoe UI", 10, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto,
            anchor="w"
        )
        label_actual.pack(fill=tk.X, pady=(10, 5))
        
        self.entry_actual = tk.Entry(
            frame_form,
            font=("Segoe UI", 11),
            show="●",
            relief=tk.FLAT,
            bg="white",
            bd=2
        )
        self.entry_actual.pack(fill=tk.X, ipady=8)
        tk.Frame(frame_form, height=2, bg=self.color_secundario).pack(fill=tk.X)
        
        # Nueva contraseña
        label_nueva = tk.Label(
            frame_form,
            text="Nueva Contraseña",
            font=("Segoe UI", 10, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto,
            anchor="w"
        )
        label_nueva.pack(fill=tk.X, pady=(20, 5))
        
        self.entry_nueva = tk.Entry(
            frame_form,
            font=("Segoe UI", 11),
            show="●",
            relief=tk.FLAT,
            bg="white",
            bd=2
        )
        self.entry_nueva.pack(fill=tk.X, ipady=8)
        tk.Frame(frame_form, height=2, bg=self.color_secundario).pack(fill=tk.X)
        
        # Confirmar contraseña
        label_confirmar = tk.Label(
            frame_form,
            text="Confirmar Nueva Contraseña",
            font=("Segoe UI", 10, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto,
            anchor="w"
        )
        label_confirmar.pack(fill=tk.X, pady=(20, 5))
        
        self.entry_confirmar = tk.Entry(
            frame_form,
            font=("Segoe UI", 11),
            show="●",
            relief=tk.FLAT,
            bg="white",
            bd=2
        )
        self.entry_confirmar.pack(fill=tk.X, ipady=8)
        tk.Frame(frame_form, height=2, bg=self.color_secundario).pack(fill=tk.X)
        
        # Requisitos de contraseña
        label_requisitos = tk.Label(
            frame_form,
            text="⚙️ Requisitos: Mínimo 4 caracteres",
            font=("Segoe UI", 8),
            bg=self.color_fondo,
            fg="#7F8C8D",
            anchor="w"
        )
        label_requisitos.pack(fill=tk.X, pady=(10, 0))
        
        # Bind Enter
        self.entry_confirmar.bind('<Return>', lambda e: self.cambiar_clave())
        
        # Botón cambiar
        boton_cambiar = tk.Button(
            frame_form,
            text="CAMBIAR CONTRASEÑA",
            font=("Segoe UI", 11, "bold"),
            bg=self.color_exito,
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=self.cambiar_clave,
            activebackground="#229954",
            activeforeground="white"
        )
        boton_cambiar.pack(fill=tk.X, pady=(25, 10), ipady=12)
        
        # Efectos hover
        boton_cambiar.bind("<Enter>", lambda e: boton_cambiar.config(bg="#229954"))
        boton_cambiar.bind("<Leave>", lambda e: boton_cambiar.config(bg=self.color_exito))
        
        self.entry_actual.focus()
    
    def cambiar_clave(self):
        """Procesa el cambio de contraseña"""
        clave_actual = self.entry_actual.get()
        clave_nueva = self.entry_nueva.get()
        clave_confirmar = self.entry_confirmar.get()
        
        # Validaciones
        if not clave_actual or not clave_nueva or not clave_confirmar:
            mb.showwarning(
                "Campos vacíos",
                "Por favor, complete todos los campos",
                parent=self.ventana
            )
            return
        
        if len(clave_nueva) < 4:
            mb.showwarning(
                "Contraseña muy corta",
                "La contraseña debe tener al menos 4 caracteres",
                parent=self.ventana
            )
            return
        
        if clave_nueva != clave_confirmar:
            mb.showerror(
                "Error",
                "Las contraseñas no coinciden",
                parent=self.ventana
            )
            self.entry_nueva.delete(0, tk.END)
            self.entry_confirmar.delete(0, tk.END)
            self.entry_nueva.focus()
            return
        
        if clave_nueva == clave_actual:
            mb.showwarning(
                "Contraseña igual",
                "La nueva contraseña debe ser diferente a la actual",
                parent=self.ventana
            )
            return
        
        # Intentar cambiar la contraseña
        exito, mensaje = self.sistema_auth.cambiar_clave(
            clave_actual,
            clave_nueva
        )
        
        if exito:
            mb.showinfo(
                "✓ Contraseña Cambiada",
                "Su contraseña ha sido cambiada exitosamente.\n\nYa puede usar el sistema.",
                parent=self.ventana
            )
            self.ventana.destroy()
            # Ejecutar callback de éxito
            if self.callback_exito:
                self.callback_exito()
        else:
            mb.showerror(
                "✗ Error",
                mensaje,
                parent=self.ventana
            )
            self.entry_actual.delete(0, tk.END)
            self.entry_actual.focus()
    
    def mostrar(self):
        """Muestra la ventana como modal"""
        self.ventana.wait_window()


class LoginApp:
    def __init__(self, usar_bd=False):
        """
        Inicializa la aplicación de login
        
        Args:
            usar_bd (bool): True para usar MySQL, False para credenciales locales
        """
        # Inicializar sistema de autenticación
        self.sistema_auth = sesion.SistemaAutenticacion(usar_bd=usar_bd)
        
        self.ventana = tk.Tk()
        self.ventana.title("Sistema de Inventario")
        self.ventana.geometry("400x500")
        self.ventana.resizable(False, False)  # No permitir maximizar ni redimensionar
        
        # Centrar la ventana en la pantalla
        self.centrar_ventana()
        
        # Configurar colores modernos
        self.color_primario = "#2C3E50"      # Azul oscuro
        self.color_secundario = "#3498DB"    # Azul claro
        self.color_acento = "#E74C3C"        # Rojo
        self.color_exito = "#27AE60"         # Verde
        self.color_fondo = "#ECF0F1"         # Gris claro
        self.color_texto = "#2C3E50"         # Azul oscuro para texto
        
        self.ventana.configure(bg=self.color_fondo)
        
        self.crear_interfaz()
        
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.ventana.update_idletasks()
        ancho_ventana = 400
        alto_ventana = 500
        ancho_pantalla = self.ventana.winfo_screenwidth()
        alto_pantalla = self.ventana.winfo_screenheight()
        x = (ancho_pantalla // 2) - (ancho_ventana // 2)
        y = (alto_pantalla // 2) - (alto_ventana // 2)
        self.ventana.geometry(f'{ancho_ventana}x{alto_ventana}+{x}+{y}')
    
    def crear_interfaz(self):
        """Crea todos los elementos de la interfaz"""
        
        # Frame superior con título
        frame_header = tk.Frame(self.ventana, bg=self.color_primario, height=120)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)
        
        # Título principal
        label_titulo = tk.Label(
            frame_header,
            text="🔐 SISTEMA DE INVENTARIO",
            font=("Segoe UI", 18, "bold"),
            bg=self.color_primario,
            fg="white"
        )
        label_titulo.pack(pady=20)
        
        label_subtitulo = tk.Label(
            frame_header,
            text="Inicio de Sesión",
            font=("Segoe UI", 11),
            bg=self.color_primario,
            fg="#BDC3C7"
        )
        label_subtitulo.pack()
        
        # Frame central para el formulario
        frame_form = tk.Frame(self.ventana, bg=self.color_fondo)
        frame_form.pack(expand=True, fill=tk.BOTH, padx=40, pady=30)
        
        # Campo de usuario
        label_usuario = tk.Label(
            frame_form,
            text="👤 Usuario",
            font=("Segoe UI", 10, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto,
            anchor="w"
        )
        label_usuario.pack(fill=tk.X, pady=(10, 5))
        
        self.entry_usuario = tk.Entry(
            frame_form,
            font=("Segoe UI", 12),
            relief=tk.FLAT,
            bg="white",
            fg=self.color_texto,
            insertbackground=self.color_secundario,
            bd=2
        )
        self.entry_usuario.pack(fill=tk.X, ipady=10)
        self.entry_usuario.focus()
        
        # Línea separadora
        tk.Frame(frame_form, height=2, bg=self.color_secundario).pack(fill=tk.X)
        
        # Campo de contraseña
        label_clave = tk.Label(
            frame_form,
            text="🔑 Contraseña",
            font=("Segoe UI", 10, "bold"),
            bg=self.color_fondo,
            fg=self.color_texto,
            anchor="w"
        )
        label_clave.pack(fill=tk.X, pady=(25, 5))
        
        self.entry_clave = tk.Entry(
            frame_form,
            font=("Segoe UI", 12),
            show="●",
            relief=tk.FLAT,
            bg="white",
            fg=self.color_texto,
            insertbackground=self.color_secundario,
            bd=2
        )
        self.entry_clave.pack(fill=tk.X, ipady=10)
        
        # Línea separadora
        tk.Frame(frame_form, height=2, bg=self.color_secundario).pack(fill=tk.X)
        
        # Bind Enter key para iniciar sesión
        self.entry_clave.bind('<Return>', lambda event: self.verificar_login())
        self.entry_usuario.bind('<Return>', lambda event: self.entry_clave.focus())
        
        # Botón de login
        self.boton_login = tk.Button(
            frame_form,
            text="INICIAR SESIÓN",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_secundario,
            fg="white",
            relief=tk.FLAT,
            cursor="hand2",
            command=self.verificar_login,
            activebackground="#2980B9",
            activeforeground="white"
        )
        self.boton_login.pack(fill=tk.X, pady=(30, 10), ipady=12)
        
        # Efectos hover para el botón
        self.boton_login.bind("<Enter>", lambda e: self.boton_login.config(bg="#2980B9"))
        self.boton_login.bind("<Leave>", lambda e: self.boton_login.config(bg=self.color_secundario))
        
        # Frame para botones inferiores
        frame_botones = tk.Frame(frame_form, bg=self.color_fondo)
        frame_botones.pack(pady=(5, 0), fill=tk.X)
        
        # Botón de ayuda
        boton_ayuda = tk.Button(
            frame_botones,
            text="❓ Ayuda",
            font=("Segoe UI", 9),
            bg=self.color_fondo,
            fg=self.color_secundario,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.mostrar_ayuda,
            activebackground=self.color_fondo,
            activeforeground=self.color_secundario,
            bd=0
        )
        boton_ayuda.pack(side=tk.LEFT)
        
        # Botón de salir
        boton_salir = tk.Button(
            frame_botones,
            text="✗ Salir",
            font=("Segoe UI", 9),
            bg=self.color_fondo,
            fg=self.color_acento,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.ventana.quit,
            activebackground=self.color_fondo,
            activeforeground=self.color_acento,
            bd=0
        )
        boton_salir.pack(side=tk.RIGHT)
        
        # Footer
        label_footer = tk.Label(
            self.ventana,
            text="© 2026 Sistema de Gestión de Inventario",
            font=("Segoe UI", 8),
            bg=self.color_fondo,
            fg="#95A5A6"
        )
        label_footer.pack(side=tk.BOTTOM, pady=10)
        
    def mostrar_ayuda(self):
        """Muestra información de ayuda con las credenciales disponibles"""
        modo = "Base de Datos MySQL" if self.sistema_auth.usar_bd else "Credenciales Locales"
        
        mensaje = f"═══════════════════════════════════\n"
        mensaje += f"     INFORMACIÓN DE ACCESO\n"
        mensaje += f"═══════════════════════════════════\n\n"
        mensaje += f"Modo actual: {modo}\n\n"
        
        if not self.sistema_auth.usar_bd:
            mensaje += "Credenciales disponibles:\n\n"
            mensaje += "👤 Usuario: admin\n"
            mensaje += "🔑 Contraseña: 1234\n\n"
            mensaje += "👤 Usuario: usuario\n"
            mensaje += "🔑 Contraseña: 1234\n\n"
            mensaje += "👤 Usuario: invitado\n"
            mensaje += "🔑 Contraseña: 0000\n\n"
            mensaje += "───────────────────────────────────\n"
            mensaje += "💡 Tip: Puedes usar cualquiera de\n"
            mensaje += "   estas credenciales para acceder."
        else:
            mensaje += "Las credenciales se verifican\n"
            mensaje += "contra la base de datos MySQL.\n\n"
            mensaje += "Contacta al administrador para\n"
            mensaje += "obtener tus credenciales."
        
        mb.showinfo("Ayuda - Credenciales", mensaje)
    
    def verificar_login(self):
        """Verifica las credenciales de login usando el sistema de autenticación"""
        usuario = self.entry_usuario.get().strip()
        clave = self.entry_clave.get()
        
        # Validar campos vacíos
        if not usuario or not clave:
            mb.showwarning(
                "Campos vacíos",
                "Por favor, complete todos los campos"
            )
            return
        
        # Verificar credenciales usando el sistema de autenticación
        exito, mensaje = self.sistema_auth.verificar_credenciales(usuario, clave)
        
        if exito:
            mb.showinfo(
                "✓ Login Exitoso",
                f"{mensaje}\n\nAcceso concedido al sistema."
            )
            # Cerrar ventana de login
            self.ventana.destroy()
            
            # Abrir el formulario de artículos
            self.abrir_sistema_inventario()
        else:
            mb.showerror(
                "✗ Login Fallido",
                f"{mensaje}\n\nIntente nuevamente."
            )
            self.entry_clave.delete(0, tk.END)
            self.entry_usuario.focus()
    
    def abrir_sistema_inventario(self):
        """Abre la ventana principal del sistema según el rol del usuario"""
        try:
            # Obtener datos del usuario que hizo login
            nombre_completo = self.sistema_auth.obtener_nombre_completo()
            rol = self.sistema_auth.obtener_rol_usuario()
            
            # Si no hay datos (modo local), usar el nombre de usuario
            if not nombre_completo or nombre_completo.strip() == "":
                nombre_completo = self.sistema_auth.obtener_usuario_actual()
            
            if not rol:
                rol = "Usuario"
            
            # Verificar si es primer ingreso
            es_primer_ingreso = self.sistema_auth.es_primer_ingreso()
            
            # Redirigir según el rol del usuario
            if rol.lower() == "administrador":
                # Dashboard de Administrador
                import dashboard_administrator
                dashboard_administrator.DashboardAdministrador(
                    nombre_admin=nombre_completo,
                    rol_admin=rol,
                    sistema_auth=self.sistema_auth,
                    primer_ingreso=es_primer_ingreso
                )
            else:
                # Dashboard de Inventario (para empleados y clientes)
                import formulario_articulos
                formulario_articulos.DashboardArticulos(
                    nombre_usuario=nombre_completo,
                    rol_usuario=rol,
                    sistema_auth=self.sistema_auth,
                    primer_ingreso=es_primer_ingreso
                )
        except Exception as e:
            mb.showerror(
                "Error",
                f"No se pudo abrir el sistema:\n{str(e)}"
            )
    
    def ejecutar(self):
        """Inicia el loop principal de la aplicación"""
        self.ventana.mainloop()


# ==============================================================================
# EJECUTAR LA APLICACIÓN
# ==============================================================================
if __name__ == "__main__":
    # Configuración: True para usar MySQL, False para credenciales locales
    USAR_BASE_DE_DATOS = True  # ← CAMBIADO A TRUE PARA USAR MYSQL
    
    # IMPORTANTE: Asegúrate de tener:
    # 1. MySQL instalado y corriendo
    # 2. Base de datos 'inventario' creada
    # 3. Tabla 'usuarios' con los campos:
    #    - Id_usuarios (int, primary key, auto_increment)
    #    - nombre (varchar)
    #    - apellido (varchar)
    #    - usuario (varchar)
    #    - clave (varchar)
    #    - rol (enum: 'cliente', 'administrador', 'empleado')
    
    # Si no tienes MySQL, cambia a: USAR_BASE_DE_DATOS = False
    # Credenciales locales: admin/1234, usuario/1234, invitado/0000
    
    app = LoginApp(usar_bd=USAR_BASE_DE_DATOS)
    app.ejecutar()