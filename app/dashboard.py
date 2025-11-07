import dash
from dash import dcc, html, Input, Output, dash_table
from flask import Flask, send_from_directory
import os
import numpy as np
import pandas as pd
from .data.sql import fetch_politica_compra

# Flask server para servir imagen y recursos estáticos
server = Flask(__name__)

@server.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

# Dash app sobre Flask
app = dash.Dash(__name__, server=server, suppress_callback_exceptions=True)

# Cargar DataFrame desde SQL
df = fetch_politica_compra()

# Valores únicos para filtros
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

# Función para crear una tarjeta KPI
def make_card(titulo, valor):
    return html.Div([
        html.H4(titulo, style={'marginBottom': '10px', 'color': '#007b8f'}),
        html.P(valor, style={'fontSize': '20px', 'fontWeight': 'bold'})
    ], style={
        'border': '1px solid #ccc',
        'padding': '20px',
        'margin': '10px',
        'width': '230px',
        'textAlign': 'center',
        'boxShadow': '2px 2px 6px rgba(0,0,0,0.1)',
        'borderRadius': '10px',
        'backgroundColor': '#f9f9f9'
    })

def create_dashboard():
    app.layout = html.Div(style={'fontFamily': 'Segoe UI, sans-serif', 'padding': '20px'}, children=[
        # ENCABEZADO
        html.Div([
            html.H1("Stock Óptimo", style={
                'fontSize': '30px',
                'color': '#007b8f',
                'margin': '0',
                'flex': '1',
                'textAlign': 'left'
            }),
            html.Img(src='/static/Morpho.png', style={'height': '60px', 'objectFit': 'contain'})
        ], style={
            'display': 'flex',
            'justifyContent': 'space-between',
            'alignItems': 'center',
            'marginBottom': '30px',
            'padding': '0 20px'
        }),

        # FILTROS SUPERIORES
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
                ['pais', 'bodega', 'categoria', 'subcategoria','codArt', 'digsa', 'britt', 'proveedor'],
                [
                    ('País', filtros['PAIS']),
                    ('Bodega', filtros['BODEGA']),
                    ('Categoría', filtros['CATEGORIA']),
                    ('Subcategoría', filtros['SUBCATEGORIA']),
                    ('Cod Articulo Descripcion', filtros['COD_ARTICULO_DESCRIPCION']),
                    ('Proveedor DIGSA', filtros['PROVEEDOR_DIGSA']),
                    ('Producto Britt', filtros['PRODUCTO_BRITT']),
                    ('Proveedor', filtros['PROVEEDOR'])
                ]
            )
        ], style={'display': 'flex', 'flexWrap': 'wrap', 'justifyContent': 'center'}),

        # FILTRO PERIODO
        html.Div([
            html.Label("Periodo:", style={'fontWeight': 'bold', 'marginTop': '20px'}),
            dcc.RadioItems(
                id='filter-periodo',
                options=[{'label': p, 'value': p} for p in filtros['PERIODO']],
                value='07 días',
                labelStyle={'display': 'inline-block', 'marginRight': '15px', 'cursor': 'pointer'},
                inputStyle={'marginRight': '5px'}
            )
        ], style={'textAlign': 'center', 'marginTop': '30px'}),

        # FILTRO CLASIFICACIÓN
        html.Div([
            html.Label("Clasificación:", style={'fontWeight': 'bold', 'marginTop': '20px'}),
            dcc.Dropdown(
                id='filter-clasificacion',
                options=[{'label': val, 'value': val} for val in filtros['CLASIFICACION']],
                value=filtros['CLASIFICACION'][0],
                clearable=False
            )
        ], style={'width': '30%', 'margin': '30px auto'}),

        # CONTENEDOR DE KPIs
        html.Div(id='kpi-container', style={'display': 'flex', 'justifyContent': 'center', 'flexWrap': 'wrap'}),

        # ----- INICIO BLOQUE: TABLA STOCK ÓPTIMO DETALLE -----
        html.Div([
            html.H3("Detalle de existencias por Bodega Cedis",
                    style={'color': '#007b8f', 'marginTop': '40px'}),
            html.P("Stock Min y Max ponderados en base al 'Por día'",
                   style={'fontSize': '12px', 'color': '#555'}),
            dcc.Loading(
                id="loading-table",
                type="default",
                children=[
                    html.Div(id='tabla-detalle-container',
                             style={'marginTop': '20px', 'overflowX': 'auto'})
                ]
            )
        ], style={
            'padding': '20px',
            'marginTop': '20px',
            'backgroundColor': '#ffffff',
            'borderRadius': '10px',
            'boxShadow': '2px 2px 8px rgba(0,0,0,0.1)'
        })
        # ----- FIN BLOQUE: TABLA STOCK ÓPTIMO DETALLE -----
    ])

    # CALLBACK PRINCIPAL PARA KPIs
    @app.callback(
        Output('kpi-container', 'children'),
        Input('filter-pais', 'value'),
        Input('filter-bodega', 'value'),
        Input('filter-categoria', 'value'),
        Input('filter-subcategoria', 'value'),
        Input('filter-codArt', 'value'),
        Input('filter-digsa', 'value'),
        Input('filter-britt', 'value'),
        Input('filter-proveedor', 'value'),
        Input('filter-clasificacion', 'value'),
        Input('filter-periodo', 'value')
    )
    def update_kpis(pais, bodega, categoria, subcat, codArt, digsa, britt, proveedor, clasificacion, periodo):
        dff = df.copy()

        # Aplicar filtros
        if pais != 'All': dff = dff[dff['PAIS_CIA'] == pais]
        if bodega != 'All': dff = dff[dff['BODEGA'] == bodega]
        if categoria != 'All': dff = dff[dff['CATEGORIA'] == categoria]
        if subcat != 'All': dff = dff[dff['SUBCATEGORIA'] == subcat]
        if codArt != 'All': dff = dff[dff['COD_ARTICULO_DESCRIPCION'] == codArt]
        if digsa != 'All': dff = dff[dff['PROVEEDOR_DIGSA'] == digsa]
        if britt != 'All': dff = dff[dff['PRODUCTO_BRITT'] == britt]
        if proveedor != 'All': dff = dff[dff['NOMBRE_COMERCIAL'] == proveedor]

        # Filtro por periodo y clasificación
        dff = dff[dff['PERIODO'] == periodo]
        total_monto = dff['VALOR_INVENTARIO_ACTUAL'].sum()
        filtro_clasif = dff[dff['CLASIFICACION'] == clasificacion]

        skus = filtro_clasif['ID_ARTICULO'].nunique()
        unidades = filtro_clasif['EXISTENCIA_ACTUAL'].sum()
        monto = filtro_clasif['VALOR_INVENTARIO_ACTUAL'].sum()
        pct = (monto / total_monto) * 100 if total_monto else 0

        return [
            make_card("SKUs", f"{skus:,}"),
            make_card("Unidades", f"{unidades:,.0f}"),
            make_card("Monto", f"${monto:,.2f}"),
            make_card("% del Total", f"{pct:.1f}%")
        ]

    # CALLBACK PARA TABLA DETALLE
    @app.callback(
        Output('tabla-detalle-container', 'children'),
        Input('filter-pais', 'value'),
        Input('filter-bodega', 'value'),
        Input('filter-categoria', 'value'),
        Input('filter-subcategoria', 'value'),
        Input('filter-codArt', 'value'),  
        Input('filter-digsa', 'value'),
        Input('filter-britt', 'value'),
        Input('filter-proveedor', 'value'),
        Input('filter-clasificacion', 'value'),
        Input('filter-periodo', 'value')
    )
    def update_tabla(pais, bodega, categoria, subcat, codArt,digsa, britt, proveedor, clasificacion, periodo):
        dff = df.copy()

        # Aplicar filtros
        if pais != 'All': dff = dff[dff['PAIS_CIA'] == pais]
        if bodega != 'All': dff = dff[dff['BODEGA'] == bodega]
        if categoria != 'All': dff = dff[dff['CATEGORIA'] == categoria]
        if subcat != 'All': dff = dff[dff['SUBCATEGORIA'] == subcat]
        if codArt != 'All': dff = dff[dff['COD_ARTICULO_DESCRIPCION'] == codArt]
        if digsa != 'All': dff = dff[dff['PROVEEDOR_DIGSA'] == digsa]
        if britt != 'All': dff = dff[dff['PRODUCTO_BRITT'] == britt]
        if proveedor != 'All': dff = dff[dff['NOMBRE_COMERCIAL'] == proveedor]

        # Filtro por periodo y clasificación
        dff = dff[(dff['PERIODO'] == periodo) & (dff['CLASIFICACION'] == clasificacion)]

        if dff.empty:
            return html.P("No hay datos para los filtros seleccionados.",
                          style={'textAlign': 'center', 'color': '#777'})

        # Simular medidas (puedes reemplazar con cálculos reales)
        #dff['STOCK_MIN'] = np.round(dff['STOCK_MIN'] * 0.9, 2)
        #dff['STOCK_MAX'] = np.round(dff['STOCK_MAX'] * 1.1, 2)

        # Cálculo Días Inventario
        dias_dict = {'07 días': 7, '30 días': 30, '60 días': 60, '90 días': 90}
        dias = dias_dict.get(periodo, 60)
        dff['Dias_Inv'] = dff['EXISTENCIA_ACTUAL'] / (dff['UNIDADES'] / dias)

        tabla = dff.groupby('PAIS_CIA', as_index=False).agg({
            'EXISTENCIA_ACTUAL': 'sum',
            'VALOR_INVENTARIO_ACTUAL': 'sum',
            'STOCK_MIN': 'mean',
            'STOCK_MAX': 'mean',
            'UNIDADES': 'sum',
            'PROMEDIO': 'mean',
            'DIAS_INV': 'mean',
            'CLASIFICACION': 'first'
        })

        # Formateo columnas
        tabla['Costo_Existencias'] = tabla['VALOR_INVENTARIO_ACTUAL'].apply(lambda x: f"${x:,.2f}")
        tabla['Existencias'] = tabla['EXISTENCIA_ACTUAL'].apply(lambda x: f"{x:,.0f}")
        tabla['Unid. Vendidas'] = tabla['UNIDADES'].apply(lambda x: f"{x:,.0f}")
        tabla['Por día'] = tabla['PROMEDIO'].apply(lambda x: f"{x:,.2f}")
        tabla['Stock Min'] = tabla['STOCK_MIN'].apply(lambda x: f"{x:,.0f}")
        tabla['Stock Max'] = tabla['STOCK_MAX'].apply(lambda x: f"{x:,.0f}")
        tabla['Días Inv.'] = tabla['DIAS_INV'].apply(lambda x: f"{x:,.2f}")

        columnas = ['País', 'Existencias', 'Costo_Existencias', 'Stock Min',
                    'Stock Max', 'Unid. Vendidas', 'Por día', 'Días Inv.', 'CLASIFICACION']

        return dash_table.DataTable(
    columns=[
        {'name': 'País', 'id': 'PAIS_CIA'},  # ← título visible, columna real
        {'name': 'Existencias', 'id': 'Existencias'},
        {'name': 'Costo Existencias', 'id': 'Costo_Existencias'},
        {'name': 'Stock Min', 'id': 'Stock Min'},
        {'name': 'Stock Max', 'id': 'Stock Max'},
        {'name': 'Unid. Vendidas', 'id': 'Unid. Vendidas'},
        {'name': 'Por día', 'id': 'Por día'},
        {'name': 'Días Inv.', 'id': 'Días Inv.'},
        {'name': 'Clasificación', 'id': 'CLASIFICACION'}
    ],
    data=tabla.to_dict('records'),
    style_table={'overflowX': 'auto'},
    style_header={
        'backgroundColor': '#007b8f',
        'color': 'white',
        'fontWeight': 'bold'
    },
    style_cell={
        'textAlign': 'center',
        'padding': '8px',
        'whiteSpace': 'normal'
    },
    style_data_conditional=[
        {'if': {'row_index': 'odd'}, 'backgroundColor': '#f8f8f8'}
    ]
)

    return app
