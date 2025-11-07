from sqlalchemy import create_engine, text
import urllib
import os
import pandas as pd
from dotenv import load_dotenv
from app.security.roles import obtener_permisos_usuario, tiene_acceso_total

load_dotenv()

def get_connection():
    driver = os.getenv("SQL_DRIVER")
    server = os.getenv("SQL_SERVER")
    database = os.getenv("SQL_DATABASE")

    connection_string = (
        f"Driver={driver};"
        f"Server={server};"
        f"Database={database};"
        f"Authentication=ActiveDirectoryInteractive"
    )

    params = urllib.parse.quote_plus(connection_string)
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
    return engine.connect()


def fetch_politica_compra(username):
    """Obtiene la data de política de compra desde Fabric, filtrando según permisos del usuario."""
    # ====================================================
    # 1️⃣ Permisos del usuario
    # ====================================================
    if tiene_acceso_total(username):
        print(f"[INFO] Usuario '{username}' tiene acceso total. Se omite filtrado por permisos.")
        permisos = None
    else:
        permisos = obtener_permisos_usuario(username)  # columnas: pais, bodega, compania
        print("[DEBUG] Permisos del usuario:")
        print(permisos)

    # ====================================================
    # 2️⃣ Base query (sin WHERE todavía)
    # ====================================================
    base_query = """
    SELECT 
        pc.ID_ARTICULO,
        pc.CLASIFICACION,
        pc.EXISTENCIA_ACTUAL,
        pc.VALOR_INVENTARIO_ACTUAL,
        pc.PROVEEDOR_DIGSA,
        pc.PERIODO,
        pc.PROMEDIO,
        pc.UNIDADES,
        pc.DIAS_INV,

        cia.PAIS_CIA,
        bod.DESCRIPCION AS BODEGA,
        bod.ID_BODEGA,

        art.CATEGORIA,
        art.SUBCATEGORIA,
        art.COD_ARTICULO_DESCRIPCION,
        art.PRODUCTO_BRITT,

        prov.NOMBRE_COMERCIAL,

        pinv.STOCK_MIN,
        pinv.STOCK_MAX
    FROM politica_compra pc
    LEFT JOIN DIM_CIA cia ON pc.NO_CIA = cia.NO_CIA
    LEFT JOIN DIM_BODEGA bod ON pc.ID_BODEGA = bod.ID_BODEGA
    LEFT JOIN DIM_ARTICULOS art ON pc.ID_ARTICULO = art.ID_ARTICULO
    LEFT JOIN DIM_PROVEEDOR_ORIG prov ON pc.ID_PROVEEDOR_ORIGINAL = prov.ID_PROVEEDOR
    LEFT JOIN politica_inventarios pinv ON pc.ID_ARTICULO = pinv.ID_ARTICULO
    """

    # ====================================================
    # 3️⃣ Construcción dinámica del WHERE
    # ====================================================
    where_clause = ""
    params = {}

    if permisos is not None and not permisos.empty:
        condiciones = []

        # 🔸 País
        paises = permisos['pais'].dropna().unique().tolist()
        if paises:
            placeholders = ', '.join([f":pais_{i}" for i in range(len(paises))])
            condiciones.append(f"cia.PAIS_CIA IN ({placeholders})")
            params.update({f"pais_{i}": p for i, p in enumerate(paises)})

        # 🔸 ID_BODEGA (compuesto: compania + bodega)
        permisos['compania'] = permisos['compania'].astype(str).str.zfill(2)
        permisos['bodega'] = permisos['bodega'].astype(str).str.zfill(2)
        permisos['ID_BODEGA'] = permisos['compania'] + permisos['bodega']

        print("[DEBUG] ID_BODEGA construidos:")
        print(permisos[['compania', 'bodega', 'ID_BODEGA']])

        bodegas = permisos['ID_BODEGA'].dropna().unique().tolist()
        if bodegas:
            placeholders = ', '.join([f":bod_{i}" for i in range(len(bodegas))])
            condiciones.append(f"bod.ID_BODEGA IN ({placeholders})")
            params.update({f"bod_{i}": b for i, b in enumerate(bodegas)})

        # 🔸 Combinar condiciones
        if condiciones:
            where_clause = "WHERE " + " AND ".join(condiciones)

    # ====================================================
    # 4️⃣ Ejecutar la consulta
    # ====================================================
    full_query = f"{base_query} {where_clause}"

    print("\n============== CONSULTA A FABRIC ==============")
    print("SQL GENERADO:\n", full_query)
    print("PARÁMETROS:\n", params)

    conn = get_connection()
    df = pd.read_sql(text(full_query), conn, params=params)
    conn.close()

    print(f"[DEBUG] DataFrame cargado: {df.shape}")
    print(df.head(5))

    return df
