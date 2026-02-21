from gestor.almacenamiento import cargar_datos, guardar_datos
from gestor.operaciones import (
    mostrar_menu, añadir_gasto, ver_total, listar_gastos, eliminar_gasto, 
    editar_gasto, grafico_por_categoria, grafico_por_mes, mostrar_resumen_mensual,
    añadir_ingreso, listar_ingresos,
    añadir_ahorro, listar_ahorros,
    mostrar_balance_mensual, mostrar_balance_total
)

def main():
    datos = cargar_datos()

    while True:
        mostrar_menu()
        opcion = input("Elige una opción: ").strip()

        # === GASTOS ===
        if opcion == "1":
            añadir_gasto(datos["gastos"])
            guardar_datos(datos)

        elif opcion == "2":
            ver_total(datos["gastos"])

        elif opcion == "3":
            listar_gastos(datos["gastos"])

        elif opcion == "8":
            eliminar_gasto(datos["gastos"])
            guardar_datos(datos)

        elif opcion == "9":
            editar_gasto(datos["gastos"])
            guardar_datos(datos)

        elif opcion == "10":
            grafico_por_categoria(datos["gastos"])

        elif opcion == "11":
            grafico_por_mes(datos["gastos"])

        elif opcion == "12":
            mostrar_resumen_mensual(datos["gastos"])
        
        elif opcion == "13":
            mostrar_balance_mensual(datos)
        
        elif opcion == "14":
            mostrar_balance_total(datos)

        # === INGRESOS ===
        elif opcion == "4":
            añadir_ingreso(datos["ingresos"])
            guardar_datos(datos)

        elif opcion == "5":
            listar_ingresos(datos["ingresos"])

        # === AHORROS ===
        elif opcion == "6":
            añadir_ahorro(datos["ahorros"])
            guardar_datos(datos)

        elif opcion == "7":
            listar_ahorros(datos["ahorros"])

        # === SALIR ===
        elif opcion == "15":
            guardar_datos(datos)
            print("Datos guardados. Hasta luego")
            break

        else:
            print("Opción no válida.")

if __name__ == "__main__":
    main()