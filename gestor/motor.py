"""
Motor de lógica del Gestor de Gastos.
Funciones puras que procesan datos sin interacción con el usuario.
"""
from datetime import date


# ─────────────────────────────────────────────────────────────────────────────
# Validación
# ─────────────────────────────────────────────────────────────────────────────

def validar_fecha(fecha_txt: str) -> str | None:
    """
    Valida una fecha en formato YYYY-MM-DD.
    Devuelve la fecha como string si es válida, None si no lo es.
    Si fecha_txt está vacío, devuelve la fecha de hoy.
    """
    if fecha_txt.strip() == "":
        return date.today().isoformat()
    
    try:
        year, month, day = map(int, fecha_txt.split("-"))
        date(year, month, day)  # Verifica que la fecha sea válida
        return fecha_txt.strip()
    except (ValueError, IndexError):
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Creación de registros
# ─────────────────────────────────────────────────────────────────────────────

def crear_gasto(cantidad: float, categoria: str, descripcion: str, fecha: str) -> dict:
    """Crea y devuelve un diccionario de gasto."""
    return {
        "tipo": "gasto",
        "cantidad": cantidad,
        "categoria": categoria,
        "descripcion": descripcion,
        "fecha": fecha
    }


def crear_ingreso(cantidad: float, concepto: str, fecha: str) -> dict:
    """Crea y devuelve un diccionario de ingreso (sueldo, extras, etc.)."""
    return {
        "tipo": "ingreso",
        "cantidad": cantidad,
        "concepto": concepto,
        "fecha": fecha
    }


def crear_ahorro(cantidad: float, descripcion: str, fecha: str) -> dict:
    """Crea y devuelve un diccionario de ahorro (transferencia a cuenta de ahorro)."""
    return {
        "tipo": "ahorro",
        "cantidad": cantidad,
        "descripcion": descripcion,
        "fecha": fecha
    }


def actualizar_gasto(gasto: dict, cantidad: float = None, categoria: str = None, 
                     descripcion: str = None, fecha: str = None) -> dict:
    """
    Actualiza los campos no-None de un gasto existente.
    Devuelve el gasto modificado.
    """
    if cantidad is not None:
        gasto["cantidad"] = cantidad
    if categoria is not None:
        gasto["categoria"] = categoria
    if descripcion is not None:
        gasto["descripcion"] = descripcion
    if fecha is not None:
        gasto["fecha"] = fecha
    return gasto


def calcular_total(gastos: list) -> float:
    """Calcula el total de todos los gastos."""
    return sum(g["cantidad"] for g in gastos)


def totales_por_categoria(gastos: list) -> dict:
    """
    Agrupa los gastos por categoría y devuelve un diccionario {categoria: total}.
    """
    totales = {}
    for g in gastos:
        cat = (g.get("categoria") or "sin categoría").strip()
        totales[cat] = totales.get(cat, 0.0) + float(g["cantidad"])
    return totales


def totales_por_mes(gastos: list) -> dict:
    """
    Agrupa los gastos por mes (YYYY-MM) y devuelve un diccionario {mes: total}.
    """
    meses = {}
    for g in gastos:
        fecha = g.get("fecha", "")
        mes = fecha[:7] if len(fecha) >= 7 else "sin fecha"
        meses[mes] = meses.get(mes, 0.0) + float(g["cantidad"])
    return meses


def filtrar_por_categoria(gastos: list, categoria: str) -> list:
    """Devuelve los gastos que coinciden con la categoría especificada."""
    cat_lower = categoria.lower().strip()
    return [g for g in gastos if g.get("categoria", "").lower().strip() == cat_lower]


def filtrar_por_mes(gastos: list, mes: str) -> list:
    """
    Devuelve los gastos que coinciden con el mes especificado (formato YYYY-MM).
    """
    return [g for g in gastos if g.get("fecha", "")[:7] == mes]


def obtener_categorias(gastos: list) -> list:
    """Devuelve una lista ordenada de categorías únicas."""
    categorias = set()
    for g in gastos:
        cat = (g.get("categoria") or "sin categoría").strip()
        categorias.add(cat)
    return sorted(categorias)


def obtener_meses(gastos: list) -> list:
    """Devuelve una lista ordenada de meses únicos (YYYY-MM)."""
    meses = set()
    for g in gastos:
        fecha = g.get("fecha", "")
        mes = fecha[:7] if len(fecha) >= 7 else "sin fecha"
        meses.add(mes)
    return sorted(meses)


def top_gastos(gastos: list, n: int = 5) -> list:
    """Devuelve los N gastos más altos ordenados de mayor a menor."""
    return sorted(gastos, key=lambda g: g["cantidad"], reverse=True)[:n]


def resumen_mensual(gastos: list, mes: str) -> dict:
    """
    Genera un resumen completo de un mes específico.
    
    Args:
        gastos: Lista completa de gastos
        mes: Mes en formato YYYY-MM
    
    Returns:
        Diccionario con:
        - mes: El mes consultado
        - total: Total gastado en el mes
        - por_categoria: Dict {categoría: total}
        - top_5: Lista de los 5 gastos más altos del mes
        - num_gastos: Cantidad de gastos en el mes
    """
    gastos_mes = filtrar_por_mes(gastos, mes)
    
    return {
        "mes": mes,
        "total": calcular_total(gastos_mes),
        "por_categoria": totales_por_categoria(gastos_mes),
        "top_5": top_gastos(gastos_mes, 5),
        "num_gastos": len(gastos_mes)
    }


# ─────────────────────────────────────────────────────────────────────────────
# Ingresos
# ─────────────────────────────────────────────────────────────────────────────

def calcular_total_ingresos(ingresos: list) -> float:
    """Calcula el total de todos los ingresos."""
    return sum(i["cantidad"] for i in ingresos)


def ingresos_por_mes(ingresos: list) -> dict:
    """Agrupa los ingresos por mes y devuelve un diccionario {mes: total}."""
    meses = {}
    for i in ingresos:
        fecha = i.get("fecha", "")
        mes = fecha[:7] if len(fecha) >= 7 else "sin fecha"
        meses[mes] = meses.get(mes, 0.0) + float(i["cantidad"])
    return meses


def filtrar_ingresos_por_mes(ingresos: list, mes: str) -> list:
    """Devuelve los ingresos del mes especificado."""
    return [i for i in ingresos if i.get("fecha", "")[:7] == mes]


# ─────────────────────────────────────────────────────────────────────────────
# Ahorros
# ─────────────────────────────────────────────────────────────────────────────

def calcular_total_ahorros(ahorros: list) -> float:
    """Calcula el total ahorrado."""
    return sum(a["cantidad"] for a in ahorros)


def ahorros_por_mes(ahorros: list) -> dict:
    """Agrupa los ahorros por mes y devuelve un diccionario {mes: total}."""
    meses = {}
    for a in ahorros:
        fecha = a.get("fecha", "")
        mes = fecha[:7] if len(fecha) >= 7 else "sin fecha"
        meses[mes] = meses.get(mes, 0.0) + float(a["cantidad"])
    return meses


def filtrar_ahorros_por_mes(ahorros: list, mes: str) -> list:
    """Devuelve los ahorros del mes especificado."""
    return [a for a in ahorros if a.get("fecha", "")[:7] == mes]


# ─────────────────────────────────────────────────────────────────────────────
# Balance general
# ─────────────────────────────────────────────────────────────────────────────

def balance_mensual(datos: dict, mes: str) -> dict:
    """
    Calcula el balance de un mes específico.
    
    Returns:
        Diccionario con:
        - mes: El mes consultado
        - ingresos: Total de ingresos
        - gastos: Total de gastos
        - ahorros: Total transferido a ahorros
        - disponible: ingresos - gastos - ahorros
        - tasa_ahorro: porcentaje del ingreso ahorrado
    """
    gastos_mes = filtrar_por_mes(datos.get("gastos", []), mes)
    ingresos_mes = filtrar_ingresos_por_mes(datos.get("ingresos", []), mes)
    ahorros_mes = filtrar_ahorros_por_mes(datos.get("ahorros", []), mes)
    
    total_ingresos = calcular_total_ingresos(ingresos_mes)
    total_gastos = calcular_total(gastos_mes)
    total_ahorros = calcular_total_ahorros(ahorros_mes)
    
    disponible = total_ingresos - total_gastos - total_ahorros
    tasa_ahorro = (total_ahorros / total_ingresos * 100) if total_ingresos > 0 else 0
    
    return {
        "mes": mes,
        "ingresos": total_ingresos,
        "gastos": total_gastos,
        "ahorros": total_ahorros,
        "disponible": disponible,
        "tasa_ahorro": tasa_ahorro
    }


def balance_total(datos: dict) -> dict:
    """
    Calcula el balance total acumulado.
    
    Returns:
        Diccionario con totales acumulados de ingresos, gastos, ahorros y disponible.
    """
    total_ingresos = calcular_total_ingresos(datos.get("ingresos", []))
    total_gastos = calcular_total(datos.get("gastos", []))
    total_ahorros = calcular_total_ahorros(datos.get("ahorros", []))
    
    return {
        "ingresos": total_ingresos,
        "gastos": total_gastos,
        "ahorros": total_ahorros,
        "disponible": total_ingresos - total_gastos - total_ahorros
    }
