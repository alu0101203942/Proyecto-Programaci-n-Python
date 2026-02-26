from flask import Flask, render_template, request, redirect, url_for, flash

# Reutilizamos tu lógica del proyecto
from gestor.motor import validar_fecha, crear_gasto, actualizar_gasto

# Intentamos usar funciones "solo gastos" si existen; si no, usamos datos completos.
try:
    from gestor.almacenamiento import cargar_gastos, guardar_gastos

    def cargar_lista_gastos():
        return cargar_gastos()

    def guardar_lista_gastos(gastos):
        guardar_gastos(gastos)

except ImportError:
    from gestor.almacenamiento import cargar_datos, guardar_datos

    def cargar_lista_gastos():
        datos = cargar_datos()
        return datos["gastos"]

    def guardar_lista_gastos(gastos):
        datos = cargar_datos()
        datos["gastos"] = gastos
        guardar_datos(datos)


app = Flask(__name__)
app.secret_key = "cambia-esto-por-algo-seguro"


@app.get("/")
def index():
    gastos = cargar_lista_gastos()
    # Orden opcional por fecha (si existe)
    gastos_ordenados = sorted(gastos, key=lambda g: g.get("fecha", "9999-99-99"))
    total = sum(float(g.get("cantidad", 0)) for g in gastos_ordenados)
    return render_template("index.html", gastos=gastos_ordenados, total=total)


@app.post("/add")
def add():
    gastos = cargar_lista_gastos()

    # Cantidad
    cantidad_txt = request.form.get("cantidad", "").strip().replace(",", ".")
    try:
        cantidad = float(cantidad_txt)
    except ValueError:
        flash("Cantidad inválida. Ej: 12.50", "error")
        return redirect(url_for("index"))

    categoria = (request.form.get("categoria", "") or "").strip() or "sin categoría"
    descripcion = (request.form.get("descripcion", "") or "").strip() or "sin descripción"
    fecha_txt = (request.form.get("fecha", "") or "").strip()

    fecha = validar_fecha(fecha_txt)
    if fecha is None:
        flash("Fecha inválida. Usa YYYY-MM-DD o déjala vacía.", "error")
        return redirect(url_for("index"))

    gasto = crear_gasto(cantidad, categoria, descripcion, fecha)
    gastos.append(gasto)
    guardar_lista_gastos(gastos)

    flash("Gasto añadido.", "ok")
    return redirect(url_for("index"))


@app.post("/delete/<int:idx>")
def delete(idx: int):
    gastos = cargar_lista_gastos()
    if 0 <= idx < len(gastos):
        gastos.pop(idx)
        guardar_lista_gastos(gastos)
        flash("Gasto eliminado.", "ok")
    else:
        flash("Índice fuera de rango.", "error")
    return redirect(url_for("index"))


@app.get("/edit/<int:idx>")
def edit_form(idx: int):
    gastos = cargar_lista_gastos()
    if not (0 <= idx < len(gastos)):
        flash("Índice fuera de rango.", "error")
        return redirect(url_for("index"))
    return render_template("edit.html", idx=idx, gasto=gastos[idx])


@app.post("/edit/<int:idx>")
def edit_save(idx: int):
    gastos = cargar_lista_gastos()
    if not (0 <= idx < len(gastos)):
        flash("Índice fuera de rango.", "error")
        return redirect(url_for("index"))

    g = gastos[idx]

    cantidad_txt = request.form.get("cantidad", "").strip().replace(",", ".")
    try:
        cantidad = float(cantidad_txt)
    except ValueError:
        flash("Cantidad inválida.", "error")
        return redirect(url_for("edit_form", idx=idx))

    categoria = (request.form.get("categoria", "") or "").strip() or "sin categoría"
    descripcion = (request.form.get("descripcion", "") or "").strip() or "sin descripción"
    fecha_txt = (request.form.get("fecha", "") or "").strip()

    fecha = validar_fecha(fecha_txt)
    if fecha is None:
        flash("Fecha inválida. Usa YYYY-MM-DD o déjala vacía.", "error")
        return redirect(url_for("edit_form", idx=idx))

    actualizar_gasto(g, cantidad, categoria, descripcion, fecha)
    guardar_lista_gastos(gastos)

    flash("Gasto actualizado.", "ok")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)