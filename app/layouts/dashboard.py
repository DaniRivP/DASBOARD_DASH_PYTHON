from dash import html, dcc
from app.components.card_dashboard import make_card
from app.data.fabric import fetch_politica_compra
from app.security.roles import obtener_permisos_usuario, tiene_acceso_total


def layout_dashboard(username):
    # 🔹 1. Consultar si tiene acceso total
    is_admin = tiene_acceso_total(username)

    # 🔹 2. Cargar datos base
    df = fetch_politica_compra(username)

    # 🔹 3. Si NO tiene acceso total, aplicar filtros según sus permisos
    if not is_admin:
        print(f"[INFO] Usuario '{username}' tiene permisos restringidos. Datos ya filtrados por SQL.")
    else:
        print(f"[INFO] Usuario '{username}' tiene acceso total.")



    # 🔹 5. Verificar si hay datos
    if df.empty:
        return html.Div([
            html.H3("No hay datos disponibles para mostrar.", 
                    style={'color': 'gray', 'textAlign': 'center'})
        ])

    # 🔹 6. Preparar filtros
    filtros = {
        'PAIS': df['PAIS_CIA'].dropna().unique(),
        'BODEGA': df['BODEGA'].dropna().unique(),
        'CATEGORIA': df['CATEGORIA'].dropna().unique(),
        'SUBCATEGORIA': df['SUBCATEGORIA'].dropna().unique(),
        'COD_ARTICULO_DESCRIPCION': df['COD_ARTICULO_DESCRIPCION'].dropna().unique(),
        'PRODUCTO_BRITT': df['PRODUCTO_BRITT'].dropna().unique(),
        'PROVEEDOR_DIGSA': df['PROVEEDOR_DIGSA'].dropna().unique(),
        'PROVEEDOR': df['NOMBRE_COMERCIAL'].dropna().unique(),
        'CLASIFICACION': df['CLASIFICACION'].dropna().unique(),
        'PERIODO': ['07 días', '30 días', '60 días', '90 días']
    }

    # ✅ Manejo seguro si CLASIFICACION está vacía
    clasificaciones = filtros['CLASIFICACION']
    clasificacion_default = clasificaciones[0] if len(clasificaciones) > 0 else None

    # 🔹 7. Construcción visual
    return html.Div(style={'fontFamily': 'Segoe UI, sans-serif', 'padding': '20px'}, children=[

        # Encabezado
        html.Div([
            html.H1("Stock Óptimo", style={
                'fontSize': '30px', 'color': '#007b8f', 'margin': '0', 'flex': '1', 'textAlign': 'left'
            }),
            html.Img(src='/static/Morpho.png', style={'height': '60px', 'objectFit': 'contain'})
        ], style={'display': 'flex', 'justifyContent': 'space-between',
                  'alignItems': 'center', 'marginBottom': '30px'}),

        # Filtros
        html.Div([
            html.Div([
                html.Label(nombre, style={'fontWeight': 'bold', 'fontSize': '12px'}),
                dcc.Dropdown(
                    id=f"filter-{id}",
                    options=[{'label': 'All', 'value': 'All'}] +
                            [{'label': val, 'value': val} for val in valores],
                    value='All',
                    clearable=False
                )
            ], style={'flex': '1', 'margin': '5px'}) for id, (nombre, valores) in zip(
                ['pais', 'bodega', 'categoria', 'subcategoria', 'codArt', 'digsa', 'britt', 'proveedor'],
                [
                    ('País', filtros['PAIS']),
                    ('Bodega', filtros['BODEGA']),
                    ('Categoría', filtros['CATEGORIA']),
                    ('Subcategoría', filtros['SUBCATEGORIA']),
                    ('Cod Artículo', filtros['COD_ARTICULO_DESCRIPCION']),
                    ('Proveedor DIGSA', filtros['PROVEEDOR_DIGSA']),
                    ('Producto Britt', filtros['PRODUCTO_BRITT']),
                    ('Proveedor', filtros['PROVEEDOR'])
                ]
            )
        ], style={'display': 'flex', 'flexWrap': 'wrap', 'justifyContent': 'center'}),

        # Periodo
        html.Div([
            html.Label("Periodo:", style={'fontWeight': 'bold', 'marginTop': '20px'}),
            dcc.RadioItems(
                id='filter-periodo',
                options=[{'label': p, 'value': p} for p in filtros['PERIODO']],
                value='07 días',
                labelStyle={'display': 'inline-block', 'marginRight': '15px'},
                inputStyle={'marginRight': '5px'}
            )
        ], style={'textAlign': 'center', 'marginTop': '30px'}),

        # Clasificación
        html.Div([
            html.Label("Clasificación:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='filter-clasificacion',
                options=[{'label': val, 'value': val} for val in clasificaciones],
                value=clasificacion_default,
                clearable=False
            )
        ], style={'width': '30%', 'margin': '30px auto'}),

        # KPIs
        html.Div(id='kpi-container', style={'display': 'flex', 'justifyContent': 'center', 'flexWrap': 'wrap'}),

        # Tabla detalle
        html.Div([
            html.H3("Detalle de existencias por Bodega Cedis", style={'color': '#007b8f'}),
            dcc.Loading(id="loading-table", children=[
                html.Div(id='tabla-detalle-container', style={'marginTop': '20px', 'overflowX': 'auto'})
            ])
        ], style={'padding': '20px', 'backgroundColor': '#ffffff', 'borderRadius': '10px'})
    ])
