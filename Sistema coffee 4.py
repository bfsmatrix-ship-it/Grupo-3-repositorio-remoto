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

lista_productos = cargar_productoss()


def pedir_texto(mensaje):
    while True:
        texto = str(input(mensaje)).strip()
        if texto:
            return texto
        print('El campo no puede estar vacío.')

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
    return None

def mostrar_productos():
    print('\nID | NOMBRE | PRECIO | STOCK')
    for p in lista_productos:
        print(f"{p.id} | {p.nombre} | S/ {float(p.precio):.2f} | {p.stock}")
    if not lista_productos:
        print('No hay productos registrados.')

def registrar_producto():
    id = siguiente_codigo()
    nombre = pedir_texto("Nombre: ")
    precio = pedir_numero("Precio: S/ ", minimo=0.01, entero=False)
    stock = pedir_numero("Stock: ", minimo=0, entero=True)
    producto = Productos(id, nombre, precio, stock)
    lista_productos.append(producto)
    print(f"Producto {producto.nombre} registrado")

def modificar_producto():
    id = pedir_texto("ID del producto a modificar: ")
    producto = buscar_producto(id)
    if not producto:
        print("Producto no encontrado.")
        return
    producto.nombre = pedir_texto('Nueva nombre: ')
    producto.precio = f'{pedir_numero("Nuevo precio: S/ ", 0.01, entero=False):.2f}'
    producto.stock = pedir_numero('Nuevo stock: ', 0, entero=True)
    print('Producto actualizado.')

def eliminar_producto():
    id = pedir_texto("ID del producto a eliminar: ")
    producto = buscar_producto(id)
    if not producto:
        print("Producto no encontrado.")
        return
    tiene_ventas = any(
    producto_vendido.id == producto.id
    for venta in historial_registros
    for producto_vendido in venta.productos_vendidos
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
    print("\n========== CIERRE DE REGISTRO ==========")
    print(f"Fecha de apertura: {registro.fecha_apertura.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"Fecha de cierre: {registro.fecha_cierre.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"Cantidad de ventas: {len(registro.ventas)}")
    print(f"Total recaudado: S/ {total_ventas:.2f}")
    print("Registro cerrado correctamente.")
    print("========================================")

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
    for i in range(cantidad_productos):
        mostrar_productos()
        id = pedir_texto("Ingrese el ID del producto: ")
        producto = buscar_producto(id)
        if not producto:
            print("Producto no encontrado.")
            return
        cantidad = pedir_numero("Cantidad a vender: ", minimo=1, entero=True)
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
    for producto, cantidad in productos_temporales:
        producto.stock -= cantidad
    registro.ventas.append(venta)
    print("\n========== VENTA REGISTRADA ==========")
    for v in venta.productos_vendidos:
        print(f'{v["nombre"]} | {v["cantidad"]} x S/ {v["precio"]:.2f} = S/ {v["subtotal"]:.2f}')
    print("--------------------------------------")
    print(f"TOTAL: S/ {venta.costo_total:.2f}")
    print(f"Fecha y hora: {venta.fecha.strftime('%d/%m/%Y %H:%M:%S')}")
    print("======================================")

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
        print(f"\n---------- VENTA {i} ----------")
        print(f"Fecha: {venta.fecha.strftime('%d/%m/%Y %H:%M:%S')}")
        for p in venta.productos_vendidos:
            print(f'{p["id"]} | {p["nombre"]} | {p["cantidad"]} x S/ {p["precio"]:.2f} = S/ {p["subtotal"]:.2f}')
        print("----------------------------------------")
        print(f"TOTAL: S/ {venta.costo_total:.2f}")
        registro_costo_total += venta.costo_total
    print("\n=========================================")
    print(f"TOTAL RECAUDADO: S/ {registro_costo_total:.2f}")
    print(f"CANTIDAD DE VENTAS: {len(registro.ventas)}")
    print("=========================================")


while True:
    print("\n========== SISTEMA DE VENTAS ==========")
    print("1. Registrar producto")
    print("2. Mostrar productos")
    print("3. Modificar producto")
    print("4. Eliminar producto")
    print("---------------------------------------")
    print("5. Abrir registro")
    print("6. Registrar venta")
    print("7. Mostrar ventas")
    print("8. Cerrar registro")
    print("---------------------------------------")
    print("9. Guardar productos")
    print("10. Salir")
    print("=======================================")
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
        guardar_productos()
        break
    else:
        print("Opción inválida. Intente nuevamente.")
