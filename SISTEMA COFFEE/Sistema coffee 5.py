from datetime import datetime
import json

class Productos:
    def __init__(self, id, nombre, precio, stock):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.stock = stock

class Venta:
    def __init__(self):
        self.productos_vendidos = []
        self.fecha = datetime.now()
        self.costo_total = 0
        self.nombre_cliente = ""
        self.metodo_pago = ""

class registros_ventas:
    def __init__(self):
        self.ventas = []
        self.fecha_apertura = datetime.now()
        self.fecha_cierre = None
        self.abierto = True

informacion_de_productos = [["001", "Cafe Americano", 5.00, 20],["002", "Capuchino", 7.50, 15],["003", "Sandwich de Pollo", 8.00, 10],
["004", "Empanada de Carne", 4.50, 12],["005", "Frapuccino", 6.00, 8],["006", "Jugo Natural", 5.50, 14],["007", "Orejitas", 2.50, 20],
["008", "Alfajores", 3.00, 15],["009", "Empanadas de Pollo", 4.00, 10]]

registro = None
historial_registros = []

def guardar_productos():
    datos_productos_a_guardar = []
    for p in lista_productos:
        datos_productos_a_guardar.append([p.id, p.nombre, p.precio, p.stock])
    with open("PRODUCTOS.json", "w", encoding="utf-8") as archivo:
        json.dump(datos_productos_a_guardar, archivo, indent=4, ensure_ascii=False)

def cargar_productoss():
    try:
        with open("PRODUCTOS.json", "r", encoding="utf-8") as archivo:
            datos_productos_a_cargae = json.load(archivo)
            return [Productos(*p) for p in datos_productos_a_cargae]
    except FileNotFoundError:
        return [Productos(*p) for p in informacion_de_productos]

def guardar_registros():
    if not historial_registros:
        print("No hay registros para guardar.")
        return
    if not any(registros.ventas for registros in historial_registros):
        print("No hay ventas en el historial de registros para guardar.")
        return
    datos_registros = []
    for registros in historial_registros:
        if not registros.ventas:
            continue
        ventas_lista = []
        for ventas in registros.ventas:
            productos_comprados = [
                [p["id"], p["nombre"], p["cantidad"], float(p["precio"]), float(p["subtotal"])]
                for p in ventas.productos_vendidos
            ]
            ventas_lista.append([
                ventas.fecha.strftime("%d/%m/%Y %H:%M:%S"),
                ventas.nombre_cliente,
                ventas.metodo_pago,
                float(ventas.costo_total),
                productos_comprados
            ])
        datos_registros.append([
            registros.fecha_apertura.strftime("%d/%m/%Y %H:%M:%S"),
            registros.fecha_cierre.strftime("%d/%m/%Y %H:%M:%S"),
            ventas_lista
        ])
    with open("REGISTROS.json", "w", encoding="utf-8") as f:
        json.dump(datos_registros, f, indent=4, ensure_ascii=False)

lista_productos = cargar_productoss()


def pedir_texto(mensaje):
    while True:
        try:
            texto = input(mensaje).strip()
            if texto == "":
                raise ValueError
            if texto:
                return texto
        except ValueError:
            print('Ingrese un texto válido.')
            return

def pedir_numero(mensaje, minimo=0, entero=False):
    while True:
        try:
            valor = input(mensaje).strip()
            valor = int(valor) if entero else float(valor)
            if valor < minimo:
                raise ValueError
            return valor
        except ValueError:
            print(f'Ingrese un número válido mayor o igual que {minimo}.')
            return

def siguiente_codigo():
    numeros = []
    for p in lista_productos:
        try:
            numeros.append(int(p.id))
        except ValueError:
            pass
    siguiente = max(numeros) + 1 if numeros else 1
    return f"{siguiente:03d}"

def buscar_producto(id):
    try:
        objetivo = int(id)
    except ValueError:
        return None
    for p in lista_productos:
        if int(p.id) == objetivo:
            return p
    return

def mostrar_productos():
    print("\n┌" + "─" * 10 + "┬" + "─" * 25 + "┬" + "─" * 12 + "┬" + "─" * 10 + "┐")
    print(f"│ {'CODIGO':<8} │ {'PRODUCTO':<23} │ {'PRECIO':>10} │ {'STOCK':>8} │")
    print("├" + "─" * 10 + "┼" + "─" * 25 + "┼" + "─" * 12 + "┼" + "─" * 10 + "┤")
    for p in lista_productos:
        print(f"│ {p.id:<8} │ {p.nombre:<23} │ {float(p.precio):>10.2f} │ {p.stock:>8} │")
    if not lista_productos:
        print('No hay productos registrados.')
    print("└" + "─" * 10 + "┴" + "─" * 25 + "┴" + "─" * 12 + "┴" + "─" * 10 + "┘")
    
def registrar_producto():
    id = siguiente_codigo()
    nombre = pedir_texto("Nombre: ")
    if not nombre:
        return
    precio = pedir_numero("Precio: S/", minimo=0.01, entero=False) 
    if not precio:
        return
    stock = pedir_numero("Stock: ", minimo=0, entero=True)
    if not stock:
        return
    producto = Productos(id, nombre, precio, stock)
    lista_productos.append(producto)
    print(f"Producto {producto.nombre} registrado")

def modificar_producto():
    id = pedir_texto("ID del producto a modificar: ")
    producto = buscar_producto(id)
    if not producto:
        print("Producto no encontrado.")
        return
    n = pedir_texto('Nuevo nombre: ')
    if not n:
        return
    p = pedir_numero("Nuevo precio: S/", 0.01, entero=False)
    if not p:
        return
    s = pedir_numero('Nuevo stock: ', 0, entero=True)
    if not s:
        return
    producto.nombre = n
    producto.precio = p
    producto.stock = s
    print('Producto actualizado.')

def eliminar_producto():
    id = pedir_texto("ID del producto a eliminar: ")
    producto = buscar_producto(id)
    if not producto:
        print("Producto no encontrado.")
        return
    tiene_ventas = any(
        pv["id"] == producto.id
        for reg in historial_registros
        for venta in reg.ventas
        for pv in venta.productos_vendidos
    )
    if tiene_ventas:
        print("No se elimina: tiene ventas registradas. Puede actualizar su stock.")
        return
    lista_productos.remove(producto)
    for i, p in enumerate(lista_productos, start=1):
        p.id = f"{i:03d}"
    print('Producto eliminado y códigos reordenados.')

def abrir_registro():
    global registro
    if registro is not None and registro.abierto:
        print("Ya existe un registro abierto.")
        return
    registro = registros_ventas()

def cerrar_registro():
    if registro is None or not registro.abierto:
        print("No hay un registro abierto para cerrar.")
        return
    registro.abierto = False
    registro.fecha_cierre = datetime.now()
    historial_registros.append(registro)
    total_ventas = sum(venta.costo_total for venta in registro.ventas)
    print("\n╔" + "═" * 48 + "╗")
    print("║" + "CIERRE DE REGISTRO".center(48) + "║")
    print("╠" + "═" * 48 + "╣")
    print(f"║ {'Fecha de apertura:':<22} {registro.fecha_apertura.strftime('%d/%m/%Y %H:%M:%S'):<23} ║")
    print(f"║ {'Fecha de cierre:':<22} {registro.fecha_cierre.strftime('%d/%m/%Y %H:%M:%S'):<23} ║")
    print("╠" + "═" * 48 + "╣")
    print(f"║ {'Cantidad de ventas:':<25} {len(registro.ventas):>20} ║")
    print(f"║ {'Total recaudado:':<25} {'S/ ' + format(total_ventas, '.2f'):>20} ║")
    print("╠" + "═" * 48 + "╣")
    print("║" + "REGISTRO CERRADO CORRECTAMENTE".center(48) + "║")
    print("╚" + "═" * 48 + "╝")

def registrar_venta():
    productos_temporales = []
    if registro is None or not registro.abierto:
        print("No hay un registro de ventas abierto.")
        return
    if not lista_productos:
        print("No hay productos registrados.")
        return
    venta = Venta()
    cantidad_productos = pedir_numero("¿Cuántos productos desea registrar?: ", minimo=1, entero=True)
    if not cantidad_productos:
        return
    for i in range(cantidad_productos):
        mostrar_productos()
        id = pedir_texto("Ingrese el ID del producto: ")
        producto = buscar_producto(id)
        if not producto:
            print("Producto no encontrado.")
            return
        cantidad = pedir_numero("Cantidad a vender: ", minimo=1, entero=True)
        if not cantidad:
            return
        if cantidad > producto.stock:
            print("Stock insuficiente.")
            return
        productos_temporales.append((producto, cantidad))
        subtotal = float(producto.precio) * cantidad
        venta.productos_vendidos.append({
            "id": producto.id,
            "nombre": producto.nombre,
            "precio": float(producto.precio),
            "cantidad": cantidad,
            "subtotal": subtotal
        })
        venta.costo_total += subtotal
        print(f"Se agregaron {cantidad} unidades de {producto.nombre}.")
    venta.nombre_cliente = pedir_texto("Nombre del cliente: ")
    if not venta.nombre_cliente:
        return
    if any(letra.isdigit() for letra in venta.nombre_cliente):
        print("El nombre del cliente no puede contener números.")
        return
    print("Método de pago:")
    print("1. Efectivo")
    print("2. Tarjeta")
    print("3. Yape")
    print("4. Plin")
    while True:
        try:
            metodo_pago_opcion = int(input("Seleccione una opción (1-4): "))
            if metodo_pago_opcion in [1, 2, 3, 4]:
                    break
            else:
                print("Opción inválida. Intente nuevamente.")
        except ValueError:
            print("Entrada inválida. Por favor, ingrese un número.")
    metodo_pago_dicc = {1: "Efectivo", 2: "Tarjeta", 3: "Yape", 4: "Plin"}
    venta.metodo_pago = metodo_pago_dicc[metodo_pago_opcion]
    for producto, cantidad in productos_temporales:
            producto.stock -= cantidad
    registro.ventas.append(venta)
    print("\n╔" + "═" * 77 + "╗")
    print("║" + "VENTA REGISTRADA".center(77) + "║")
    print("╠" + "═" * 77 + "╣")
    print(f"║ NOMBRE DEL CLIENTE: {venta.nombre_cliente:<55} ║")
    print(f"║ MÉTODO DE PAGO: {venta.metodo_pago:<59} ║")
    print(f"║ FECHA Y HORA: {venta.fecha.strftime('%d/%m/%Y - %H:%M:%S'):<61} ║")
    print(f"║ TOTAL DE LA VENTA: S/{round(venta.costo_total, 2):<54} ║")
    print("╠" + "═" * 10 + "╦" + "═" * 25 + "╦" + "═" * 10 + "╦" + "═" * 14 + "╦" + "═" * 14 + "╣")
    print(f"║ {'CODIGO':<8} ║ {'PRODUCTO':<23} ║ {'CANTIDAD':>8} ║ {'PRECIO':>12} ║ {'SUBTOTAL':>12} ║")
    print("╠" + "═" * 10 + "╬" + "═" * 25 + "╬" + "═" * 10 + "╬" + "═" * 14 + "╬" + "═" * 14 + "╣")
    for v in venta.productos_vendidos:
        print(f"║ {v['id']:<8} ║ {v['nombre']:<23} ║ {v['cantidad']:>8} ║ {v['precio']:>12.2f} ║ {v['subtotal']:>12.2f} ║")
    print("╚" + "═" * 10 + "╩" + "═" * 25 + "╩" + "═" * 10 + "╩" + "═" * 14 + "╩" + "═" * 14 + "╝")

def mostrar_ventas():
    registro_costo_total = 0
    if registro is None:
        print("No hay ningún registro disponible.")
        return
    if not registro.ventas:
        print("No hay ventas registradas.")
        return
    print("\n========== HISTORIAL DE VENTAS ==========")
    for i, venta in enumerate(registro.ventas, start=1):
        print(f"\n╔{'═' * 77}╗")
        print(f"║{f'VENTA {i}':^77}║")
        print(f"╠{'═' * 77}╣")
        print(f"║ FECHA Y HORA: {venta.fecha.strftime('%d/%m/%Y - %H:%M:%S'):<61} ║")
        print("╠" + "═" * 10 + "╦" + "═" * 25 + "╦" + "═" * 10 + "╦" + "═" * 14 + "╦" + "═" * 14 + "╣")
        print(f"║ {'CODIGO':<8} ║ {'PRODUCTO':<23} ║ {'CANTIDAD':>8} ║ {'PRECIO':>12} ║ {'SUBTOTAL':>12} ║")
        print("╠" + "═" * 10 + "╬" + "═" * 25 + "╬" + "═" * 10 + "╬" + "═" * 14 + "╬" + "═" * 14 + "╣")
        for p in venta.productos_vendidos:
            print(f"║ {p['id']:<8} ║ {p['nombre']:<23} ║ {p['cantidad']:>8} ║ {p['precio']:>12.2f} ║ {p['subtotal']:>12.2f} ║")
        print(f"╠{'═' * 77}╣")
        print(f"║ TOTAL DE LA VENTA: S/{round(venta.costo_total, 2):<54} ║")
        print("╚" + "═" * 77 + "╝")
        registro_costo_total += venta.costo_total
    print("\n╔" + "═" * 40 + "╗")
    print(f"║ {'RESUMEN DEL REGISTRO':^38} ║")
    print("╠" + "═" * 40 + "╣")
    print(f"║ {'TOTAL RECAUDADO:':<24} S/ {registro_costo_total:>10.2f} ║")
    print(f"║ {'CANTIDAD DE VENTAS:':<24} {len(registro.ventas):>13} ║")
    print("╚" + "═" * 40 + "╝")

def menu():
    while True:
        print("\n╔" + "═" * 42 + "╗")
        print("║" + "SISTEMA DE VENTAS".center(42) + "║")
        print("╠" + "═" * 42 + "╣")
        print(f"║ {'1. Registrar producto':<40} ║")
        print(f"║ {'2. Mostrar productos':<40} ║")
        print(f"║ {'3. Modificar producto':<40} ║")
        print(f"║ {'4. Eliminar producto':<40} ║")
        print("╠" + "═" * 42 + "╣")
        print(f"║ {'5. Abrir registro':<40} ║")
        print(f"║ {'6. Registrar venta':<40} ║")
        print(f"║ {'7. Mostrar ventas':<40} ║")
        print(f"║ {'8. Cerrar registro':<40} ║")
        print("╠" + "═" * 42 + "╣")
        print(f"║ {'9. Guardar productos':<40} ║")
        print(f"║ {'10. Guardar registros':<40} ║")
        print(f"║ {'11. Salir':<40} ║")
        print("╚" + "═" * 42 + "╝")
        opcion = input("Seleccione una opción: ")
        if opcion == "1":
            registrar_producto()
        elif opcion == "2":
            mostrar_productos()
        elif opcion == "3":
            modificar_producto()
        elif opcion == "4":
            eliminar_producto()
        elif opcion == "5":
            abrir_registro()
        elif opcion == "6":
            registrar_venta()
        elif opcion == "7":
            mostrar_ventas()
        elif opcion == "8":
            cerrar_registro()
        elif opcion == "9":
            guardar_productos()
        elif opcion == "10":
            guardar_registros()
        elif opcion == "11":
            exit()
        else:
            print("Opción inválida. Intente nuevamente.")

menu()
