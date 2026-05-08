# ==============================================================================
# Script de Prueba - Sistema de Autenticación
# ==============================================================================

import sesion

print("="*70)
print("           PRUEBA DEL SISTEMA DE AUTENTICACIÓN")
print("="*70)

# Crear instancia del sistema (modo local, sin BD)
print("\n[1] Probando modo LOCAL (sin base de datos)...")
auth = sesion.SistemaAutenticacion(usar_bd=False)

# Probar credenciales correctas
print("\n[PRUEBA 1] Credenciales correctas (admin/1234)")
exito, mensaje = auth.verificar_credenciales("admin", "1234")
print(f"   Resultado: {'✓ EXITOSO' if exito else '✗ FALLIDO'}")
print(f"   Mensaje: {mensaje}")

# Probar contraseña incorrecta
print("\n[PRUEBA 2] Contraseña incorrecta (admin/9999)")
exito, mensaje = auth.verificar_credenciales("admin", "9999")
print(f"   Resultado: {'✓ EXITOSO' if exito else '✗ FALLIDO'}")
print(f"   Mensaje: {mensaje}")

# Probar usuario inexistente
print("\n[PRUEBA 3] Usuario inexistente (noexiste/1234)")
exito, mensaje = auth.verificar_credenciales("noexiste", "1234")
print(f"   Resultado: {'✓ EXITOSO' if exito else '✗ FALLIDO'}")
print(f"   Mensaje: {mensaje}")

# Probar otros usuarios
print("\n[PRUEBA 4] Usuario 'usuario' (usuario/1234)")
exito, mensaje = auth.verificar_credenciales("usuario", "1234")
print(f"   Resultado: {'✓ EXITOSO' if exito else '✗ FALLIDO'}")
print(f"   Mensaje: {mensaje}")

print("\n[PRUEBA 5] Usuario 'invitado' (invitado/0000)")
exito, mensaje = auth.verificar_credenciales("invitado", "0000")
print(f"   Resultado: {'✓ EXITOSO' if exito else '✗ FALLIDO'}")
print(f"   Mensaje: {mensaje}")

# Obtener usuario actual
print(f"\n[INFO] Usuario actual en sesión: {auth.obtener_usuario_actual()}")

# Cerrar sesión
auth.cerrar_sesion()
print(f"[INFO] Después de cerrar sesión: {auth.obtener_usuario_actual()}")

# Probar función simple
print("\n[2] Probando función simple de validación...")
print("\n[PRUEBA 6] Función validar_credenciales_simples")
resultado = sesion.validar_credenciales_simples("admin", "1234")
print(f"   admin/1234: {'✓ VÁLIDO' if resultado else '✗ INVÁLIDO'}")

resultado = sesion.validar_credenciales_simples("admin", "9999")
print(f"   admin/9999: {'✓ VÁLIDO' if resultado else '✗ INVÁLIDO'}")

print("\n" + "="*70)
print("           PRUEBAS COMPLETADAS")
print("="*70)

# Mostrar resumen de credenciales disponibles
print("\n📋 CREDENCIALES DISPONIBLES EN MODO LOCAL:")
print("   - Usuario: admin     | Contraseña: 1234")
print("   - Usuario: usuario   | Contraseña: 1234")
print("   - Usuario: invitado  | Contraseña: 0000")
print("\n" + "="*70)

input("\nPresiona Enter para salir...")
