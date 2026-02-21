"""
Interfaz de usuario (consola) del Gestor de Gastos.
Funciones que manejan input/output y dibujan gráficos.
"""
from gestor.motor import (
    validar_fecha, crear_gasto, actualizar_gasto,
    calcular_total, totales_por_categoria, totales_por_mes,
    obtener_meses, resumen_mensual,
    crear_ingreso, crear_ahorro,
    calcular_total_ingresos, calcular_total_ahorros,
    balance_mensual, balance_total
)


def mostrar_menu():
    print("\n--- Gestor de Finanzas ---")
    print("─── Gastos ───")
    print("1. Agregar gasto")
    print("2. Ver total gastos")
    print("3. Ver lista de gastos")
    print("─── Ingresos ───")
    print("4. Agregar ingreso (sueldo, etc.)")
    print("5. Ver ingresos")
    print("─── Ahorros ───")
    print("6. Agregar ahorro")
    print("7. Ver ahorros")
    print("─── Análisis ───")
    print("8. Eliminar gasto")
    print("9. Editar gasto")
    print("10. Gráfico por categorías")
    print("11. Gráfico por meses")
    print("12. Resumen mensual de gastos")
    print("13. Balance mensual completo")
    print("14. Balance total")
    print("─────────────")
    print("15. Salir")


def listar_gastos(gastos):
    """Muestra la lista de gastos en consola."""
    if not gastos:
        print("No hay gastos registrados.")
        return
    print("\n-----Lista de Gastos-----")
    for i, g in enumerate(gastos, start=1):
        fecha = g.get("fecha", "Sin Fecha")
        print(f"{i}. {fecha} | {g['categoria']}| {g['cantidad']}€ | {g['descripcion']}")


def ver_total(gastos):
    """Muestra el total gastado."""
    total = calcular_total(gastos)
    print(f"Total gastado: €{total:.2f}")


def pedir_fecha():
    """Pide y valida una fecha al usuario."""
    fecha_txt = input("Fecha (YYYY-MM-DD) o Enter para hoy: ").strip()
    fecha = validar_fecha(fecha_txt)
    if fecha is None:
        print("Fecha no válida. Usa el formato YYYY-MM-DD")
    return fecha


def añadir_gasto(gastos):
    """Solicita datos al usuario y añade un nuevo gasto."""
    try:
        cantidad = float(input("Cantidad (€): ").replace(",", "."))
    except ValueError:
        print("Cantidad no válida. Por favor, ingrese un número.")
        return

    categoria = input("Categoría: ").strip()
    descripcion = input("Descripción: ").strip()
    
    fecha = pedir_fecha()
    if fecha is None:
        return

    gasto = crear_gasto(cantidad, categoria, descripcion, fecha)
    gastos.append(gasto)
    print("Gasto añadido correctamente.")


def eliminar_gasto(gastos):
    """Solicita al usuario qué gasto eliminar."""
    if not gastos:
        print("No hay gastos para eliminar.")
        return
    listar_gastos(gastos)

    try:
        numero = int(input("Número del gasto a eliminar: "))
        if numero < 1 or numero > len(gastos):
            print("Número no válido.")
            return
    except ValueError:
        print("Entrada no válida. Por favor, ingrese un número.")
        return
    
    gasto = gastos[numero - 1]
    confirmar = input(f"¿Eliminar '{gasto['descripcion']}' por {gasto['cantidad']}€? (s/n): ").strip().lower()
    if confirmar != "s":
        print("Eliminación cancelada.")
        return
    
    gastos.pop(numero - 1)
    print("Gasto eliminado.")


def editar_gasto(gastos):
    """Solicita al usuario qué gasto editar y los nuevos valores."""
    if not gastos:
        print("No hay gastos para editar.")
        return
    listar_gastos(gastos)

    try:
        numero = int(input("Número del gasto a editar: "))
        if numero < 1 or numero > len(gastos):
            print("Número no válido.")
            return
    except ValueError:
        print("Entrada no válida. Por favor, ingrese un número.")
        return
    
    gasto = gastos[numero - 1]

    # Pedir nuevos valores (vacío = mantener actual)
    nueva_cantidad = input(f"Cantidad (€) [{gasto['cantidad']}]: ").strip()
    nueva_categoria = input(f"Categoría [{gasto['categoria']}]: ").strip()
    nueva_descripcion = input(f"Descripción [{gasto['descripcion']}]: ").strip()
    
    fecha_actual = gasto.get("fecha", "Sin Fecha")
    nueva_fecha_txt = input(f"Fecha (YYYY-MM-DD) [{fecha_actual}]: ").strip()

    # Procesar valores
    cantidad = None
    if nueva_cantidad:
        try:
            cantidad = float(nueva_cantidad.replace(",", "."))
        except ValueError:
            print("Cantidad no válida. Se mantiene la actual.")

    categoria = nueva_categoria if nueva_categoria else None
    descripcion = nueva_descripcion if nueva_descripcion else None
    
    fecha = None
    if nueva_fecha_txt:
        fecha = validar_fecha(nueva_fecha_txt)
        if fecha is None:
            print("Fecha no válida. Se mantiene la actual.")

    actualizar_gasto(gasto, cantidad, categoria, descripcion, fecha)
    print("Gasto actualizado.")


def dibujar_barras(datos: dict, titulo: str, xlabel: str, ylabel: str, archivo: str = None):
    """
    Dibuja un gráfico de barras genérico.
    
    Args:
        datos: Diccionario {etiqueta: valor}
        titulo: Título del gráfico
        xlabel: Etiqueta del eje X
        ylabel: Etiqueta del eje Y
        archivo: Nombre del archivo PNG (sin extensión). Si es None, pide al usuario.
    """
    import matplotlib.pyplot as plt

    etiquetas = sorted(datos.keys())
    valores = [datos[e] for e in etiquetas]

    plt.figure()
    plt.bar(etiquetas, valores)
    plt.title(titulo)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    if archivo is None:
        archivo = input("Nombre del archivo para guardar el gráfico (sin extensión): ").strip()
    if not archivo:
        archivo = "grafico"
    
    plt.savefig(f"{archivo}.png")
    print(f"Gráfico guardado como '{archivo}.png'")


def grafico_por_categoria(gastos):
    """Muestra gráfico de gastos por categoría."""
    if not gastos:
        print("No hay gastos para mostrar en el gráfico.")
        return
    
    datos = totales_por_categoria(gastos)
    dibujar_barras(datos, "Gastos por Categoría", "Categoría", "Total (€)", None)


def grafico_por_mes(gastos):
    """Muestra gráfico de gastos por mes."""
    if not gastos:
        print("No hay gastos para mostrar en el gráfico.")
        return
    
    datos = totales_por_mes(gastos)
    dibujar_barras(datos, "Gastos por Mes", "Mes", "Total (€)", None)


def mostrar_resumen_mensual(gastos):
    """
    Muestra un resumen completo de un mes:
    - Total del mes
    - Totales por categoría
    - Top 5 gastos
    - Gráfico del mes
    """
    if not gastos:
        print("No hay gastos registrados.")
        return
    
    # Mostrar meses disponibles
    meses = obtener_meses(gastos)
    print("\nMeses disponibles:")
    for i, m in enumerate(meses, start=1):
        print(f"  {i}. {m}")
    
    # Pedir mes
    mes_input = input("\nIngresa el mes (YYYY-MM) o número de la lista: ").strip()
    
    # Permitir selección por número
    try:
        idx = int(mes_input) - 1
        if 0 <= idx < len(meses):
            mes = meses[idx]
        else:
            print("Número no válido.")
            return
    except ValueError:
        mes = mes_input
    
    # Obtener resumen
    resumen = resumen_mensual(gastos, mes)
    
    if resumen["num_gastos"] == 0:
        print(f"\nNo hay gastos registrados en {mes}.")
        return
    
    # Mostrar resumen
    print(f"\n{'='*50}")
    print(f"  RESUMEN DE {mes}")
    print(f"{'='*50}")
    
    print(f"\nTotal del mes: €{resumen['total']:.2f}")
    print(f"   Número de gastos: {resumen['num_gastos']}")
    
    print(f"\nPor categoría:")
    for cat, total in sorted(resumen["por_categoria"].items(), key=lambda x: x[1], reverse=True):
        print(f"   • {cat}: €{total:.2f}")
    
    print(f"\nTop 5 gastos:")
    for i, g in enumerate(resumen["top_5"], start=1):
        print(f"   {i}. €{g['cantidad']:.2f} - {g['categoria']} - {g['descripcion']}")
    
    # Preguntar si quiere el gráfico
    generar = input("\n¿Generar gráfico del mes? (s/n): ").strip().lower()
    if generar == "s":
        dibujar_barras(
            resumen["por_categoria"],
            f"Gastos de {mes}",
            "Categoría",
            "Total (€)",
            f"resumen_{mes}"
        )


# ─────────────────────────────────────────────────────────────────────────────
# Ingresos
# ─────────────────────────────────────────────────────────────────────────────

def añadir_ingreso(ingresos):
    """Solicita datos al usuario y añade un nuevo ingreso."""
    try:
        cantidad = float(input("Cantidad (€): ").replace(",", "."))
    except ValueError:
        print("Cantidad no válida. Por favor, ingrese un número.")
        return

    concepto = input("Concepto (ej: Sueldo, Freelance, Extra): ").strip()
    if not concepto:
        concepto = "Sueldo"
    
    fecha = pedir_fecha()
    if fecha is None:
        return

    ingreso = crear_ingreso(cantidad, concepto, fecha)
    ingresos.append(ingreso)
    print(f"Ingreso de €{cantidad:.2f} añadido correctamente.")


def listar_ingresos(ingresos):
    """Muestra la lista de ingresos en consola."""
    if not ingresos:
        print("No hay ingresos registrados.")
        return
    
    print("\n-----Lista de Ingresos-----")
    total = 0
    for i, ing in enumerate(ingresos, start=1):
        fecha = ing.get("fecha", "Sin Fecha")
        cantidad = ing["cantidad"]
        total += cantidad
        print(f"{i}. {fecha} | {ing['concepto']} | €{cantidad:.2f}")
    
    print(f"\nTotal ingresos: €{total:.2f}")


# ─────────────────────────────────────────────────────────────────────────────
# Ahorros
# ─────────────────────────────────────────────────────────────────────────────

def añadir_ahorro(ahorros):
    """Solicita datos al usuario y añade una transferencia a ahorros."""
    try:
        cantidad = float(input("Cantidad a ahorrar (€): ").replace(",", "."))
    except ValueError:
        print("Cantidad no válida. Por favor, ingrese un número.")
        return

    descripcion = input("Descripción (ej: Ahorro mensual, Fondo emergencia): ").strip()
    if not descripcion:
        descripcion = "Ahorro"
    
    fecha = pedir_fecha()
    if fecha is None:
        return

    ahorro = crear_ahorro(cantidad, descripcion, fecha)
    ahorros.append(ahorro)
    print(f"Ahorro de €{cantidad:.2f} registrado correctamente.")


def listar_ahorros(ahorros):
    """Muestra la lista de ahorros en consola."""
    if not ahorros:
        print("No hay ahorros registrados.")
        return
    
    print("\n-----Lista de Ahorros-----")
    total = 0
    for i, ah in enumerate(ahorros, start=1):
        fecha = ah.get("fecha", "Sin Fecha")
        cantidad = ah["cantidad"]
        total += cantidad
        print(f"{i}. {fecha} | {ah['descripcion']} | €{cantidad:.2f}")
    
    print(f"\nTotal ahorrado: €{total:.2f}")


# ─────────────────────────────────────────────────────────────────────────────
# Balance
# ─────────────────────────────────────────────────────────────────────────────

def mostrar_balance_mensual(datos):
    """Muestra el balance completo de un mes (ingresos - gastos - ahorros)."""
    # Recopilar todos los meses de todas las fuentes
    todos_meses = set()
    for g in datos.get("gastos", []):
        fecha = g.get("fecha", "")
        if len(fecha) >= 7:
            todos_meses.add(fecha[:7])
    for i in datos.get("ingresos", []):
        fecha = i.get("fecha", "")
        if len(fecha) >= 7:
            todos_meses.add(fecha[:7])
    for a in datos.get("ahorros", []):
        fecha = a.get("fecha", "")
        if len(fecha) >= 7:
            todos_meses.add(fecha[:7])
    
    meses = sorted(todos_meses)
    
    if not meses:
        print("No hay datos registrados.")
        return
    
    print("\nMeses disponibles:")
    for i, m in enumerate(meses, start=1):
        print(f"  {i}. {m}")
    
    mes_input = input("\nIngresa el mes (YYYY-MM) o número de la lista: ").strip()
    
    try:
        idx = int(mes_input) - 1
        if 0 <= idx < len(meses):
            mes = meses[idx]
        else:
            print("Número no válido.")
            return
    except ValueError:
        mes = mes_input
    
    balance = balance_mensual(datos, mes)
    
    print(f"\n{'='*50}")
    print(f"  BALANCE DE {mes}")
    print(f"{'='*50}")
    
    print(f"\nIngresos:    €{balance['ingresos']:>10.2f}")
    print(f"Gastos:      €{balance['gastos']:>10.2f}")
    print(f"Ahorros:     €{balance['ahorros']:>10.2f}")
    print(f"{'─'*30}")
    print(f"Disponible:  €{balance['disponible']:>10.2f}")
    
    if balance['ingresos'] > 0:
        print(f"\nTasa de ahorro: {balance['tasa_ahorro']:.1f}%")


def mostrar_balance_total(datos):
    """Muestra el balance total acumulado."""
    balance = balance_total(datos)
    
    print(f"\n{'='*50}")
    print(f"  BALANCE TOTAL ACUMULADO")
    print(f"{'='*50}")
    
    print(f"\nTotal ingresos:   €{balance['ingresos']:>10.2f}")
    print(f"Gastos:     €{balance['gastos']:>10.2f}")
    print(f"Ahorros:   €{balance['ahorros']:>10.2f}")
    print(f"{'─'*35}")
    print(f"Disponible: €{balance['disponible']:>10.2f}")


