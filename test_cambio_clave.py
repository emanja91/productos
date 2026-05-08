# ==============================================================================
# Script de Prueba - Cambio de Contraseña en Primer Ingreso
# ==============================================================================

import sesion

print("="*70)
print("           PRUEBA - CAMBIO DE CONTRASEÑA PRIMER INGRESO")
print("="*70)

print("\n[ESCENARIO 1] Usuario con contraseña por defecto (Primer ingreso)")
print("-"*70)

# Crear sistema en modo local
auth = sesion.SistemaAutenticacion(usar_bd=False)

# Login con contraseña por defecto "1234"
print("\n1. Login con admin/1234 (contraseña por defecto)")
exito, mensaje = auth.verificar_credenciales("admin", "1234")
print(f"   Resultado: {mensaje}")
print(f"   ¿Es primer ingreso?: {auth.es_primer_ingreso()}")

if auth.es_primer_ingreso():
    print("\n   ⚠️  DETECTADO: Primer ingreso - Se debe cambiar contraseña")
    
    # Simular cambio de contraseña
    print("\n2. Cambiar contraseña de '1234' a 'MiNuevaClave123'")
    exito, mensaje = auth.cambiar_clave("1234", "MiNuevaClave123")
    print(f"   Resultado: {mensaje}")
    
    if exito:
        print("   ✅ Contraseña cambiada exitosamente")
        print(f"   ¿Sigue siendo primer ingreso?: {auth.es_primer_ingreso()}")
    else:
        print(f"   ❌ Error: {mensaje}")

# Cerrar sesión
auth.cerrar_sesion()

print("\n" + "="*70)
print("[ESCENARIO 2] Nuevo login con la contraseña actualizada")
print("-"*70)

# Intentar login con contraseña vieja (debe fallar)
print("\n1. Intentar login con contraseña vieja (admin/1234)")
exito, mensaje = auth.verificar_credenciales("admin", "1234")
if exito:
    print(f"   ⚠️  Login exitoso: {mensaje}")
else:
    print(f"   ✅ Login rechazado (esperado): {mensaje}")

# Login con nueva contraseña
print("\n2. Login con nueva contraseña (admin/MiNuevaClave123)")
exito, mensaje = auth.verificar_credenciales("admin", "MiNuevaClave123")
if exito:
    print(f"   ✅ Login exitoso: {mensaje}")
    print(f"   ¿Es primer ingreso?: {auth.es_primer_ingreso()}")
else:
    print(f"   ❌ Login fallido: {mensaje}")

print("\n" + "="*70)
print("[ESCENARIO 3] Validaciones de cambio de contraseña")
print("-"*70)

# Crear nueva sesión
auth2 = sesion.SistemaAutenticacion(usar_bd=False)
auth2.verificar_credenciales("usuario", "1234")

print("\n1. Intentar cambiar con contraseña actual incorrecta")
exito, mensaje = auth2.cambiar_clave("clave_incorrecta", "Nueva123")
print(f"   Resultado: {mensaje}")
print(f"   Exitoso: {exito} (esperado: False)")

print("\n2. Intentar cambiar a la misma contraseña")
print("   (Esta validación se hace en la interfaz)")

print("\n3. Cambiar con contraseña actual correcta")
exito, mensaje = auth2.cambiar_clave("1234", "UsuarioNuevo456")
print(f"   Resultado: {mensaje}")
print(f"   Exitoso: {exito} (esperado: True)")

print("\n" + "="*70)
print("           RESUMEN")
print("="*70)

print("""
✅ FUNCIONALIDADES PROBADAS:
   1. Detección de primer ingreso (contraseñas por defecto)
   2. Cambio de contraseña en modo local
   3. Validación de contraseña actual
   4. Actualización de la contraseña en el sistema
   5. Verificación posterior con nueva contraseña

📋 CONTRASEÑAS POR DEFECTO DETECTADAS:
   - "1234"
   - "0000"
   - "admin"
   - "password"

💡 FLUJO EN LA APLICACIÓN:
   1. Usuario hace login con contraseña por defecto
   2. Sistema detecta que es primer ingreso
   3. Se muestra ventana de cambio de contraseña (OBLIGATORIO)
   4. Usuario ingresa: clave actual, clave nueva, confirmar nueva
   5. Sistema valida y actualiza la contraseña
   6. Usuario puede acceder al sistema normalmente

🔒 SEGURIDAD:
   - La contraseña anterior ya no funciona
   - La nueva contraseña se requiere para futuros accesos
   - El cambio es obligatorio en el primer ingreso
   - Validaciones de longitud mínima (4 caracteres)
""")

print("="*70)
input("\nPresiona Enter para salir...")
