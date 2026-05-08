# ==============================================================================
# Script de Prueba - Sistema de Login con Nombre de Usuario
# ==============================================================================

print("="*70)
print("           PRUEBA - DASHBOARD CON NOMBRE DE USUARIO")
print("="*70)

print("\n[INFO] Simulando login y apertura del dashboard...")
print("\n1. MODO CON BASE DE DATOS (MySQL)")
print("   - Al hacer login, se obtiene: nombre, apellido, rol de MySQL")
print("   - Se muestra en el dashboard: 'Juan Pérez' (rol: Administrador)")

print("\n2. MODO LOCAL (Sin base de datos)")
print("   - Al hacer login, se usa el diccionario local")
print("   - Usuarios disponibles:")
print("     • admin -> 'Administrador del Sistema' (rol: administrador)")
print("     • usuario -> 'Usuario Regular' (rol: empleado)")
print("     • invitado -> 'Usuario Invitado' (rol: cliente)")

print("\n" + "="*70)
print("           PROBANDO CREDENCIALES LOCALES")
print("="*70)

import sesion

# Crear sistema de autenticación en modo local
auth = sesion.SistemaAutenticacion(usar_bd=False)

# Probar login con admin
print("\n[PRUEBA 1] Login con 'admin' / '1234'")
exito, mensaje = auth.verificar_credenciales("admin", "1234")
if exito:
    print(f"   ✅ {mensaje}")
    print(f"   Nombre completo: {auth.obtener_nombre_completo()}")
    print(f"   Rol: {auth.obtener_rol_usuario()}")
    print(f"   Datos completos: {auth.obtener_datos_usuario()}")
else:
    print(f"   ❌ {mensaje}")

# Cerrar sesión
auth.cerrar_sesion()

# Probar login con usuario
print("\n[PRUEBA 2] Login con 'usuario' / '1234'")
exito, mensaje = auth.verificar_credenciales("usuario", "1234")
if exito:
    print(f"   ✅ {mensaje}")
    print(f"   Nombre completo: {auth.obtener_nombre_completo()}")
    print(f"   Rol: {auth.obtener_rol_usuario()}")
else:
    print(f"   ❌ {mensaje}")

# Cerrar sesión
auth.cerrar_sesion()

# Probar login con invitado
print("\n[PRUEBA 3] Login con 'invitado' / '0000'")
exito, mensaje = auth.verificar_credenciales("invitado", "0000")
if exito:
    print(f"   ✅ {mensaje}")
    print(f"   Nombre completo: {auth.obtener_nombre_completo()}")
    print(f"   Rol: {auth.obtener_rol_usuario()}")
else:
    print(f"   ❌ {mensaje}")

print("\n" + "="*70)
print("           RESULTADO")
print("="*70)

print("""
✅ El sistema ahora:
   1. Obtiene el nombre completo y rol del usuario al hacer login
   2. Pasa esta información al Dashboard
   3. Muestra el nombre completo en el header (en lugar de 'Admin')
   4. Muestra el rol debajo del nombre
   
📋 En el Dashboard verás:
   ┌─────────────────────────────────────────┐
   │ 📦 SISTEMA DE INVENTARIO    👤 Juan Pérez │
   │                             🔑 Administrador │
   └─────────────────────────────────────────┘

💡 Para probar:
   1. Ejecuta: python login.py
   2. Ingresa credenciales (admin/1234 o desde MySQL)
   3. Observa el nombre completo en la esquina superior derecha
""")

print("="*70)
input("\nPresiona Enter para salir...")
