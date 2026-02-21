import json

FILE = "gastos.json"

def guardar_datos(datos: dict):
    """Guarda todos los datos financieros (gastos, ingresos, ahorros)."""
    with open(FILE, "w", encoding="utf-8") as file:
        json.dump(datos, file, indent=4, ensure_ascii=False)


def cargar_datos() -> dict:
    """
    Carga todos los datos financieros.
    Devuelve un diccionario con las claves: gastos, ingresos, ahorros.
    Compatible con el formato antiguo (lista de gastos).
    """
    try:
        with open(FILE, "r", encoding="utf-8") as file:
            datos = json.load(file)
            
            # Si es una lista (formato antiguo), convertir a nuevo formato
            if isinstance(datos, list):
                datos = {"gastos": datos, "ingresos": [], "ahorros": []}
            
            # Asegurar que todas las claves existen
            if "gastos" not in datos:
                datos["gastos"] = []
            if "ingresos" not in datos:
                datos["ingresos"] = []
            if "ahorros" not in datos:
                datos["ahorros"] = []
            return datos
    except FileNotFoundError:
        return {"gastos": [], "ingresos": [], "ahorros": []}


# Compatibilidad con código anterior
def guardar_gastos(gastos):
    """Compatibilidad: guarda solo gastos en la nueva estructura."""
    datos = cargar_datos()
    datos["gastos"] = gastos
    guardar_datos(datos)


def cargar_gastos():
    """Compatibilidad: carga solo los gastos."""
    return cargar_datos()["gastos"]