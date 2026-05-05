import streamlit as st
import pandas as pd
import sqlite3
from datetime import date
from io import BytesIO

# =========================================================
# CONFIGURACIÓN GENERAL
# =========================================================

st.set_page_config(
    page_title="PastaControl Pro",
    page_icon="🍝",
    layout="wide"
)

DB_NAME = "pastas_pro.db"

USUARIO_APP = "admin"
CLAVE_APP = "1234"


# =========================================================
# ESTILOS
# =========================================================

st.markdown("""
<style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 34px;
        font-weight: 800;
        color: #2b2b2b;
        margin-bottom: 4px;
    }

    .subtitle {
        font-size: 15px;
        color: #777;
        margin-bottom: 20px;
    }

    .card {
        background: #ffffff;
        padding: 18px;
        border-radius: 18px;
        border: 1px solid #eeeeee;
        box-shadow: 0 3px 12px rgba(0,0,0,0.05);
    }

    .section {
        font-size: 24px;
        font-weight: 700;
        margin-top: 10px;
        margin-bottom: 10px;
    }

    .success-box {
        background: #eaf8ef;
        padding: 12px;
        border-radius: 12px;
        color: #1e6b3a;
        font-weight: 600;
    }

    .warning-box {
        background: #fff4df;
        padding: 12px;
        border-radius: 12px;
        color: #8a5a00;
        font-weight: 600;
    }

    div.stButton > button {
        border-radius: 12px;
        height: 3em;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# BASE DE DATOS
# =========================================================

def conectar():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def ejecutar(query, params=()):
    conn = conectar()
    cur = conn.cursor()
    cur.execute(query, params)
    conn.commit()
    conn.close()


def consultar(query, params=()):
    conn = conectar()
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def inicializar_db():
    conn = conectar()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT UNIQUE NOT NULL,
        categoria TEXT,
        unidad TEXT,
        precio_venta REAL DEFAULT 0,
        costo_estimado REAL DEFAULT 0,
        stock REAL DEFAULT 0,
        activo INTEGER DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT UNIQUE NOT NULL,
        telefono TEXT,
        direccion TEXT,
        localidad TEXT,
        tipo_cliente TEXT,
        observaciones TEXT,
        activo INTEGER DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        cliente TEXT,
        producto TEXT,
        cantidad REAL DEFAULT 0,
        unidad TEXT,
        precio_unitario REAL DEFAULT 0,
        total REAL DEFAULT 0,
        costo_estimado REAL DEFAULT 0,
        ganancia_estimada REAL DEFAULT 0,
        dinero_blanco REAL DEFAULT 0,
        dinero_negro REAL DEFAULT 0,
        tipo_dinero TEXT,
        medio_pago TEXT,
        observaciones TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS produccion (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        producto TEXT,
        kilos_producidos REAL DEFAULT 0,
        observaciones TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS proveedores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT UNIQUE NOT NULL,
        telefono TEXT,
        direccion TEXT,
        producto_que_provee TEXT,
        precio_referencia REAL DEFAULT 0,
        observaciones TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS compras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        proveedor TEXT,
        insumo TEXT,
        cantidad REAL DEFAULT 0,
        unidad TEXT,
        precio_total REAL DEFAULT 0,
        precio_unitario REAL DEFAULT 0,
        observaciones TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS caja (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,
        tipo TEXT,
        concepto TEXT,
        importe REAL DEFAULT 0,
        observaciones TEXT
    )
    """)

    conn.commit()
    conn.close()


inicializar_db()


# =========================================================
# FUNCIONES
# =========================================================

def dinero(valor):
    try:
        return f"$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return "$ 0,00"


def exportar_excel(df):
    salida = BytesIO()
    with pd.ExcelWriter(salida, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Reporte")
    return salida.getvalue()


def productos_activos():
    return consultar("SELECT * FROM productos WHERE activo = 1 ORDER BY nombre")


def clientes_activos():
    return consultar("SELECT * FROM clientes WHERE activo = 1 ORDER BY nombre")


def proveedores_lista():
    return consultar("SELECT * FROM proveedores ORDER BY nombre")


# =========================================================
# LOGIN
# =========================================================

if "login" not in st.session_state:
    st.session_state.login = False

if not st.session_state.login:
    st.markdown("<div class='main-title'>🍝 PastaControl Pro</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Sistema profesional para gestión diaria de fábrica de pastas</div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:
        st.subheader("Ingreso al sistema")
        usuario = st.text_input("Usuario")
        clave = st.text_input("Contraseña", type="password")

        if st.button("Ingresar"):
            if usuario == USUARIO_APP and clave == CLAVE_APP:
                st.session_state.login = True
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")

    st.info("Usuario de prueba: admin | Contraseña: 1234")
    st.stop()


# =========================================================
# MENÚ
# =========================================================

st.sidebar.title("🍝 PastaControl Pro")
st.sidebar.caption("Control diario de fábrica de pastas")

menu = st.sidebar.radio(
    "Menú",
    [
        "Inicio",
        "Ventas",
        "Clientes",
        "Productos",
        "Producción",
        "Compras",
        "Proveedores",
        "Caja diaria",
        "Reportes",
        "Configuración"
    ]
)

if st.sidebar.button("Cerrar sesión"):
    st.session_state.login = False
    st.rerun()


# =========================================================
# INICIO
# =========================================================

if menu == "Inicio":
    st.markdown("<div class='main-title'>Panel principal</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Resumen del día y situación general del negocio</div>", unsafe_allow_html=True)

    hoy = date.today().isoformat()

    ventas_hoy = consultar("""
        SELECT 
            IFNULL(SUM(total), 0) AS total,
            IFNULL(SUM(dinero_blanco), 0) AS blanco,
            IFNULL(SUM(dinero_negro), 0) AS negro,
            IFNULL(SUM(cantidad), 0) AS cantidad,
            IFNULL(SUM(ganancia_estimada), 0) AS ganancia
        FROM ventas
        WHERE fecha = ?
    """, (hoy,))

    compras_hoy = consultar("""
        SELECT IFNULL(SUM(precio_total), 0) AS total
        FROM compras
        WHERE fecha = ?
    """, (hoy,))

    caja_hoy = consultar("""
        SELECT 
            IFNULL(SUM(CASE WHEN tipo = 'Ingreso' THEN importe ELSE 0 END), 0) AS ingresos,
            IFNULL(SUM(CASE WHEN tipo = 'Egreso' THEN importe ELSE 0 END), 0) AS egresos
        FROM caja
        WHERE fecha = ?
    """, (hoy,))

    total_ventas = float(ventas_hoy["total"].iloc[0])
    blanco = float(ventas_hoy["blanco"].iloc[0])
    negro = float(ventas_hoy["negro"].iloc[0])
    cantidad = float(ventas_hoy["cantidad"].iloc[0])
    ganancia = float(ventas_hoy["ganancia"].iloc[0])
    compras = float(compras_hoy["total"].iloc[0])
    ingresos_caja = float(caja_hoy["ingresos"].iloc[0])
    egresos_caja = float(caja_hoy["egresos"].iloc[0])

    saldo = total_ventas + ingresos_caja - compras - egresos_caja

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ventas de hoy", dinero(total_ventas))
    col2.metric("Dinero blanco", dinero(blanco))
    col3.metric("Dinero negro", dinero(negro))
    col4.metric("Cantidad vendida", f"{cantidad:.2f}")

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Ganancia estimada", dinero(ganancia))
    col6.metric("Compras de hoy", dinero(compras))
    col7.metric("Movimientos caja", dinero(ingresos_caja - egresos_caja))
    col8.metric("Saldo estimado", dinero(saldo))

    st.divider()

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Producto más vendido de hoy")
        top_producto = consultar("""
            SELECT producto, SUM(cantidad) AS cantidad
            FROM ventas
            WHERE fecha = ?
            GROUP BY producto
            ORDER BY cantidad DESC
            LIMIT 1
        """, (hoy,))

        if top_producto.empty:
            st.info("Todavía no hay ventas cargadas hoy.")
        else:
            st.success(f"{top_producto['producto'].iloc[0]} - {top_producto['cantidad'].iloc[0]:.2f}")

    with col_b:
        st.subheader("Alertas de stock")
        stock_bajo = consultar("""
            SELECT nombre, stock, unidad
            FROM productos
            WHERE activo = 1 AND stock <= 5
            ORDER BY stock ASC
        """)

        if stock_bajo.empty:
            st.success("No hay productos con stock bajo.")
        else:
            st.warning("Hay productos con stock bajo.")
            st.dataframe(stock_bajo, use_container_width=True)

    st.divider()

    st.subheader("Evolución de ventas")
    evolucion = consultar("""
        SELECT fecha, SUM(total) AS total
        FROM ventas
        GROUP BY fecha
        ORDER BY fecha
    """)

    if evolucion.empty:
        st.info("No hay ventas para mostrar.")
    else:
        evolucion["fecha"] = pd.to_datetime(evolucion["fecha"])
        st.line_chart(evolucion.set_index("fecha")["total"])


# =========================================================
# VENTAS
# =========================================================

elif menu == "Ventas":
    st.markdown("<div class='main-title'>Ventas</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Carga diaria de ventas por cliente, producto y tipo de dinero</div>", unsafe_allow_html=True)

    productos = productos_activos()
    clientes = clientes_activos()

    if productos.empty:
        st.warning("Primero cargá productos.")
    else:
        with st.form("form_ventas"):
            col1, col2, col3 = st.columns(3)

            fecha_venta = col1.date_input("Fecha", value=date.today())

            cliente = "Consumidor final"
            if clientes.empty:
                cliente = col2.text_input("Cliente", value="Consumidor final")
            else:
                opciones_clientes = ["Consumidor final"] + clientes["nombre"].tolist()
                cliente = col2.selectbox("Cliente", opciones_clientes)

            producto = col3.selectbox("Producto", productos["nombre"].tolist())

            datos_producto = productos[productos["nombre"] == producto].iloc[0]

            unidad = datos_producto["unidad"]
            precio_base = float(datos_producto["precio_venta"])
            costo_base = float(datos_producto["costo_estimado"])

            col4, col5, col6 = st.columns(3)

            cantidad = col4.number_input(f"Cantidad vendida ({unidad})", min_value=0.0, step=0.5)
            precio_unitario = col5.number_input("Precio unitario", min_value=0.0, value=precio_base, step=100.0)
            medio_pago = col6.selectbox("Medio de pago", ["Efectivo", "Transferencia", "Débito", "Crédito", "Cuenta corriente", "Otro"])

            total = cantidad * precio_unitario
            costo_total = cantidad * costo_base
            ganancia = total - costo_total

            col7, col8, col9 = st.columns(3)

            tipo_dinero = col7.selectbox("Tipo de dinero", ["Blanco", "Negro", "Mixto"])

            dinero_blanco = 0.0
            dinero_negro = 0.0

            if tipo_dinero == "Blanco":
                dinero_blanco = total
            elif tipo_dinero == "Negro":
                dinero_negro = total
            else:
                dinero_blanco = col8.number_input("Importe en blanco", min_value=0.0, max_value=float(total), step=100.0)
                dinero_negro = total - dinero_blanco
                col9.metric("Importe en negro", dinero(dinero_negro))

            st.divider()

            c1, c2, c3 = st.columns(3)
            c1.metric("Total venta", dinero(total))
            c2.metric("Costo estimado", dinero(costo_total))
            c3.metric("Ganancia estimada", dinero(ganancia))

            observaciones = st.text_area("Observaciones")

            guardar = st.form_submit_button("Guardar venta")

            if guardar:
                if cantidad <= 0:
                    st.error("La cantidad debe ser mayor a cero.")
                else:
                    ejecutar("""
                        INSERT INTO ventas (
                            fecha, cliente, producto, cantidad, unidad, precio_unitario,
                            total, costo_estimado, ganancia_estimada,
                            dinero_blanco, dinero_negro, tipo_dinero, medio_pago, observaciones
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        fecha_venta.isoformat(),
                        cliente,
                        producto,
                        cantidad,
                        unidad,
                        precio_unitario,
                        total,
                        costo_total,
                        ganancia,
                        dinero_blanco,
                        dinero_negro,
                        tipo_dinero,
                        medio_pago,
                        observaciones
                    ))

                    nuevo_stock = float(datos_producto["stock"]) - cantidad
                    ejecutar("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, int(datos_producto["id"])))

                    st.success("Venta guardada correctamente.")

    st.divider()

    st.subheader("Últimas ventas")
    ventas = consultar("""
        SELECT fecha, cliente, producto, cantidad, unidad, precio_unitario, total,
               dinero_blanco, dinero_negro, tipo_dinero, medio_pago, ganancia_estimada
        FROM ventas
        ORDER BY fecha DESC, id DESC
        LIMIT 100
    """)

    if ventas.empty:
        st.info("No hay ventas cargadas.")
    else:
        st.dataframe(ventas, use_container_width=True)


# =========================================================
# CLIENTES
# =========================================================

elif menu == "Clientes":
    st.markdown("<div class='main-title'>Clientes</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Registro de clientes y análisis de compras</div>", unsafe_allow_html=True)

    with st.form("form_cliente"):
        col1, col2, col3 = st.columns(3)

        nombre = col1.text_input("Nombre / Razón social")
        telefono = col2.text_input("Teléfono")
        localidad = col3.text_input("Localidad")

        direccion = st.text_input("Dirección")
        tipo_cliente = st.selectbox("Tipo de cliente", ["Minorista", "Mayorista", "Revendedor", "Gastronómico", "Otro"])
        observaciones = st.text_area("Observaciones")

        guardar = st.form_submit_button("Guardar cliente")

        if guardar:
            if nombre.strip() == "":
                st.error("El nombre es obligatorio.")
            else:
                try:
                    ejecutar("""
                        INSERT INTO clientes (nombre, telefono, direccion, localidad, tipo_cliente, observaciones, activo)
                        VALUES (?, ?, ?, ?, ?, ?, 1)
                    """, (nombre.strip(), telefono, direccion, localidad, tipo_cliente, observaciones))
                    st.success("Cliente guardado correctamente.")
                except sqlite3.IntegrityError:
                    st.error("Ese cliente ya existe.")

    st.divider()

    clientes = consultar("""
        SELECT id, nombre, telefono, localidad, tipo_cliente, observaciones
        FROM clientes
        WHERE activo = 1
        ORDER BY nombre
    """)

    if clientes.empty:
        st.info("Todavía no hay clientes cargados.")
    else:
        st.dataframe(clientes, use_container_width=True)

        st.subheader("Resumen de compras por cliente")

        resumen = consultar("""
            SELECT cliente, COUNT(*) AS cantidad_compras, SUM(total) AS total_comprado,
                   MAX(fecha) AS ultima_compra
            FROM ventas
            GROUP BY cliente
            ORDER BY total_comprado DESC
        """)

        if resumen.empty:
            st.info("Todavía no hay ventas por cliente.")
        else:
            st.dataframe(resumen, use_container_width=True)


# =========================================================
# PRODUCTOS
# =========================================================

elif menu == "Productos":
    st.markdown("<div class='main-title'>Productos</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Lista de productos, precios, costos y stock</div>", unsafe_allow_html=True)

    with st.form("form_producto"):
        col1, col2, col3 = st.columns(3)

        nombre = col1.text_input("Nombre del producto")
        categoria = col2.selectbox("Categoría", ["Pastas frescas", "Ravioles", "Ñoquis", "Sorrentinos", "Tapas", "Masas", "Otros"])
        unidad = col3.selectbox("Unidad", ["Kg", "Unidad", "Docena", "Caja"])

        col4, col5, col6 = st.columns(3)

        precio_venta = col4.number_input("Precio de venta", min_value=0.0, step=100.0)
        costo_estimado = col5.number_input("Costo estimado", min_value=0.0, step=100.0)
        stock = col6.number_input("Stock inicial", min_value=0.0, step=1.0)

        guardar = st.form_submit_button("Guardar producto")

        if guardar:
            if nombre.strip() == "":
                st.error("El nombre es obligatorio.")
            else:
                try:
                    ejecutar("""
                        INSERT INTO productos (nombre, categoria, unidad, precio_venta, costo_estimado, stock, activo)
                        VALUES (?, ?, ?, ?, ?, ?, 1)
                    """, (nombre.strip(), categoria, unidad, precio_venta, costo_estimado, stock))
                    st.success("Producto guardado correctamente.")
                except sqlite3.IntegrityError:
                    st.error("Ese producto ya existe.")

    st.divider()

    productos = consultar("""
        SELECT id, nombre, categoria, unidad, precio_venta, costo_estimado, stock,
        CASE 
            WHEN precio_venta > 0 THEN ROUND(((precio_venta - costo_estimado) / precio_venta) * 100, 2)
            ELSE 0
        END AS margen_porcentaje
        FROM productos
        WHERE activo = 1
        ORDER BY nombre
    """)

    if productos.empty:
        st.info("No hay productos cargados.")
    else:
        st.dataframe(productos, use_container_width=True)

        st.subheader("Editar producto")

        seleccionado = st.selectbox("Producto a editar", productos["nombre"].tolist())
        prod = productos[productos["nombre"] == seleccionado].iloc[0]

        with st.form("editar_producto"):
            col1, col2, col3 = st.columns(3)

            nuevo_nombre = col1.text_input("Nombre", value=prod["nombre"])
            nueva_categoria = col2.text_input("Categoría", value=prod["categoria"])
            nueva_unidad = col3.text_input("Unidad", value=prod["unidad"])

            col4, col5, col6 = st.columns(3)

            nuevo_precio = col4.number_input("Precio venta", min_value=0.0, value=float(prod["precio_venta"]), step=100.0)
            nuevo_costo = col5.number_input("Costo", min_value=0.0, value=float(prod["costo_estimado"]), step=100.0)
            nuevo_stock = col6.number_input("Stock", min_value=0.0, value=float(prod["stock"]), step=1.0)

            col_btn1, col_btn2 = st.columns(2)
            actualizar = col_btn1.form_submit_button("Actualizar")
            desactivar = col_btn2.form_submit_button("Desactivar")

            if actualizar:
                ejecutar("""
                    UPDATE productos
                    SET nombre = ?, categoria = ?, unidad = ?, precio_venta = ?, costo_estimado = ?, stock = ?
                    WHERE id = ?
                """, (nuevo_nombre, nueva_categoria, nueva_unidad, nuevo_precio, nuevo_costo, nuevo_stock, int(prod["id"])))
                st.success("Producto actualizado.")

            if desactivar:
                ejecutar("UPDATE productos SET activo = 0 WHERE id = ?", (int(prod["id"]),))
                st.warning("Producto desactivado.")


# =========================================================
# PRODUCCIÓN
# =========================================================

elif menu == "Producción":
    st.markdown("<div class='main-title'>Producción</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Control diario de kilos producidos</div>", unsafe_allow_html=True)

    productos = productos_activos()

    if productos.empty:
        st.warning("Primero cargá productos.")
    else:
        with st.form("form_produccion"):
            col1, col2, col3 = st.columns(3)

            fecha_prod = col1.date_input("Fecha", value=date.today())
            producto = col2.selectbox("Producto", productos["nombre"].tolist())
            kilos = col3.number_input("Kilos producidos", min_value=0.0, step=1.0)

            obs = st.text_area("Observaciones")

            guardar = st.form_submit_button("Guardar producción")

            if guardar:
                if kilos <= 0:
                    st.error("Los kilos deben ser mayores a cero.")
                else:
                    ejecutar("""
                        INSERT INTO produccion (fecha, producto, kilos_producidos, observaciones)
                        VALUES (?, ?, ?, ?)
                    """, (fecha_prod.isoformat(), producto, kilos, obs))

                    prod = productos[productos["nombre"] == producto].iloc[0]
                    nuevo_stock = float(prod["stock"]) + kilos
                    ejecutar("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, int(prod["id"])))

                    st.success("Producción cargada correctamente.")

    st.divider()

    produccion = consultar("""
        SELECT fecha, producto, SUM(kilos_producidos) AS kilos_producidos
        FROM produccion
        GROUP BY fecha, producto
        ORDER BY fecha DESC
    """)

    ventas_kg = consultar("""
        SELECT fecha, producto, SUM(cantidad) AS kilos_vendidos
        FROM ventas
        WHERE unidad = 'Kg'
        GROUP BY fecha, producto
    """)

    if produccion.empty:
        st.info("No hay producción cargada.")
    else:
        comparacion = pd.merge(produccion, ventas_kg, on=["fecha", "producto"], how="left")
        comparacion["kilos_vendidos"] = comparacion["kilos_vendidos"].fillna(0)
        comparacion["diferencia"] = comparacion["kilos_producidos"] - comparacion["kilos_vendidos"]
        st.dataframe(comparacion, use_container_width=True)


# =========================================================
# COMPRAS
# =========================================================

elif menu == "Compras":
    st.markdown("<div class='main-title'>Compras</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Compras de materia prima e insumos</div>", unsafe_allow_html=True)

    proveedores = proveedores_lista()

    if proveedores.empty:
        st.warning("Primero cargá proveedores.")
    else:
        with st.form("form_compra"):
            col1, col2, col3 = st.columns(3)

            fecha_compra = col1.date_input("Fecha", value=date.today())
            proveedor = col2.selectbox("Proveedor", proveedores["nombre"].tolist())
            insumo = col3.text_input("Insumo")

            col4, col5, col6 = st.columns(3)

            cantidad = col4.number_input("Cantidad", min_value=0.0, step=1.0)
            unidad = col5.selectbox("Unidad", ["Kg", "Unidad", "Litro", "Caja", "Bolsa"])
            precio_total = col6.number_input("Precio total", min_value=0.0, step=100.0)

            precio_unitario = precio_total / cantidad if cantidad > 0 else 0

            st.metric("Precio unitario", dinero(precio_unitario))

            obs = st.text_area("Observaciones")

            guardar = st.form_submit_button("Guardar compra")

            if guardar:
                if insumo.strip() == "":
                    st.error("El insumo es obligatorio.")
                elif cantidad <= 0:
                    st.error("La cantidad debe ser mayor a cero.")
                else:
                    ejecutar("""
                        INSERT INTO compras (fecha, proveedor, insumo, cantidad, unidad, precio_total, precio_unitario, observaciones)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (fecha_compra.isoformat(), proveedor, insumo, cantidad, unidad, precio_total, precio_unitario, obs))
                    st.success("Compra guardada.")

    st.divider()

    compras = consultar("""
        SELECT fecha, proveedor, insumo, cantidad, unidad, precio_total, precio_unitario, observaciones
        FROM compras
        ORDER BY fecha DESC, id DESC
    """)

    if compras.empty:
        st.info("No hay compras cargadas.")
    else:
        st.dataframe(compras, use_container_width=True)


# =========================================================
# PROVEEDORES
# =========================================================

elif menu == "Proveedores":
    st.markdown("<div class='main-title'>Proveedores</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Listado y seguimiento de proveedores</div>", unsafe_allow_html=True)

    with st.form("form_proveedor"):
        col1, col2 = st.columns(2)

        nombre = col1.text_input("Nombre del proveedor")
        telefono = col2.text_input("Teléfono")

        direccion = st.text_input("Dirección")

        col3, col4 = st.columns(2)

        producto = col3.text_input("Producto que provee")
        precio = col4.number_input("Precio de referencia", min_value=0.0, step=100.0)

        obs = st.text_area("Observaciones")

        guardar = st.form_submit_button("Guardar proveedor")

        if guardar:
            if nombre.strip() == "":
                st.error("El nombre es obligatorio.")
            else:
                try:
                    ejecutar("""
                        INSERT INTO proveedores (nombre, telefono, direccion, producto_que_provee, precio_referencia, observaciones)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (nombre, telefono, direccion, producto, precio, obs))
                    st.success("Proveedor guardado.")
                except sqlite3.IntegrityError:
                    st.error("Ese proveedor ya existe.")

    st.divider()

    proveedores = proveedores_lista()

    if proveedores.empty:
        st.info("No hay proveedores cargados.")
    else:
        st.dataframe(proveedores, use_container_width=True)


# =========================================================
# CAJA DIARIA
# =========================================================

elif menu == "Caja diaria":
    st.markdown("<div class='main-title'>Caja diaria</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Ingresos y egresos manuales del día</div>", unsafe_allow_html=True)

    with st.form("form_caja"):
        col1, col2, col3 = st.columns(3)

        fecha_caja = col1.date_input("Fecha", value=date.today())
        tipo = col2.selectbox("Tipo", ["Ingreso", "Egreso"])
        concepto = col3.text_input("Concepto")

        importe = st.number_input("Importe", min_value=0.0, step=100.0)
        obs = st.text_area("Observaciones")

        guardar = st.form_submit_button("Guardar movimiento")

        if guardar:
            if concepto.strip() == "":
                st.error("El concepto es obligatorio.")
            elif importe <= 0:
                st.error("El importe debe ser mayor a cero.")
            else:
                ejecutar("""
                    INSERT INTO caja (fecha, tipo, concepto, importe, observaciones)
                    VALUES (?, ?, ?, ?, ?)
                """, (fecha_caja.isoformat(), tipo, concepto, importe, obs))
                st.success("Movimiento guardado.")

    st.divider()

    movimientos = consultar("""
        SELECT fecha, tipo, concepto, importe, observaciones
        FROM caja
        ORDER BY fecha DESC, id DESC
    """)

    if movimientos.empty:
        st.info("No hay movimientos de caja.")
    else:
        st.dataframe(movimientos, use_container_width=True)


# =========================================================
# REPORTES
# =========================================================

elif menu == "Reportes":
    st.markdown("<div class='main-title'>Reportes</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Análisis por período y exportación de información</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    desde = col1.date_input("Desde", value=date.today().replace(day=1))
    hasta = col2.date_input("Hasta", value=date.today())

    ventas = consultar("""
        SELECT *
        FROM ventas
        WHERE fecha BETWEEN ? AND ?
        ORDER BY fecha DESC
    """, (desde.isoformat(), hasta.isoformat()))

    compras = consultar("""
        SELECT *
        FROM compras
        WHERE fecha BETWEEN ? AND ?
        ORDER BY fecha DESC
    """, (desde.isoformat(), hasta.isoformat()))

    caja = consultar("""
        SELECT *
        FROM caja
        WHERE fecha BETWEEN ? AND ?
        ORDER BY fecha DESC
    """, (desde.isoformat(), hasta.isoformat()))

    total_ventas = ventas["total"].sum() if not ventas.empty else 0
    total_blanco = ventas["dinero_blanco"].sum() if not ventas.empty else 0
    total_negro = ventas["dinero_negro"].sum() if not ventas.empty else 0
    total_ganancia = ventas["ganancia_estimada"].sum() if not ventas.empty else 0
    total_compras = compras["precio_total"].sum() if not compras.empty else 0

    ingresos_caja = caja[caja["tipo"] == "Ingreso"]["importe"].sum() if not caja.empty else 0
    egresos_caja = caja[caja["tipo"] == "Egreso"]["importe"].sum() if not caja.empty else 0

    saldo = total_ventas + ingresos_caja - total_compras - egresos_caja

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ventas", dinero(total_ventas))
    col2.metric("Blanco", dinero(total_blanco))
    col3.metric("Negro", dinero(total_negro))
    col4.metric("Ganancia estimada", dinero(total_ganancia))

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Compras", dinero(total_compras))
    col6.metric("Caja ingresos", dinero(ingresos_caja))
    col7.metric("Caja egresos", dinero(egresos_caja))
    col8.metric("Saldo final", dinero(saldo))

    st.divider()

    if ventas.empty:
        st.info("No hay ventas en este período.")
    else:
        st.subheader("Ranking productos más vendidos")
        ranking = ventas.groupby("producto", as_index=False).agg({
            "cantidad": "sum",
            "total": "sum",
            "ganancia_estimada": "sum"
        }).sort_values("cantidad", ascending=False)

        st.dataframe(ranking, use_container_width=True)
        st.bar_chart(ranking.set_index("producto")["cantidad"])

        st.subheader("Ventas por cliente")
        clientes_resumen = ventas.groupby("cliente", as_index=False).agg({
            "total": "sum",
            "cantidad": "sum",
            "ganancia_estimada": "sum"
        }).sort_values("total", ascending=False)

        st.dataframe(clientes_resumen, use_container_width=True)

        st.subheader("Ventas por día")
        por_dia = ventas.groupby("fecha", as_index=False).agg({
            "total": "sum",
            "dinero_blanco": "sum",
            "dinero_negro": "sum"
        })

        st.dataframe(por_dia, use_container_width=True)
        st.line_chart(por_dia.set_index("fecha")["total"])

        st.divider()

        st.subheader("Exportar información")

        st.download_button(
            "Descargar ventas en Excel",
            data=exportar_excel(ventas),
            file_name="ventas.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        if not compras.empty:
            st.download_button(
                "Descargar compras en Excel",
                data=exportar_excel(compras),
                file_name="compras.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        if not caja.empty:
            st.download_button(
                "Descargar caja en Excel",
                data=exportar_excel(caja),
                file_name="caja.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )


# =========================================================
# CONFIGURACIÓN
# =========================================================

elif menu == "Configuración":
    st.markdown("<div class='main-title'>Configuración</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Datos generales del sistema</div>", unsafe_allow_html=True)

    st.info("La información se guarda en la base de datos local `pastas_pro.db`.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Productos", consultar("SELECT COUNT(*) AS total FROM productos")["total"].iloc[0])
    col2.metric("Clientes", consultar("SELECT COUNT(*) AS total FROM clientes")["total"].iloc[0])
    col3.metric("Ventas", consultar("SELECT COUNT(*) AS total FROM ventas")["total"].iloc[0])
    col4.metric("Proveedores", consultar("SELECT COUNT(*) AS total FROM proveedores")["total"].iloc[0])

    st.divider()

    st.subheader("Datos de acceso")
    st.write("Usuario actual:")
    st.code(USUARIO_APP)

    st.write("Contraseña actual:")
    st.code(CLAVE_APP)

    st.warning("Para venderla a un cliente real, después cambiamos usuario y contraseña.")