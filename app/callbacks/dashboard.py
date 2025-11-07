from dash import Input, Output, html
import pandas as pd
from app.components.card_dashboard import make_card
import dash_ag_grid as dag


# 🔹 Función de normalización (fuera de cualquier callback)
def normalizar(texto):
    """Limpia y estandariza texto para comparaciones consistentes."""
    if pd.isnull(texto):
        return ""
    return str(texto).strip().upper()


def register_callbacks(app, df):


    # ==============================================
    # 🔸 CALLBACK 1: KPIs principales
    # ==============================================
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

        # 🔸 Aplicar filtros dinámicos
        if pais != 'All': dff = dff[dff['PAIS_CIA'] == pais]
        if bodega != 'All': dff = dff[dff['BODEGA'] == bodega]
        if categoria != 'All': dff = dff[dff['CATEGORIA'] == categoria]
        if subcat != 'All': dff = dff[dff['SUBCATEGORIA'] == subcat]
        if codArt != 'All': dff = dff[dff['COD_ARTICULO_DESCRIPCION'] == codArt]
        if digsa != 'All': dff = dff[dff['PROVEEDOR_DIGSA'] == digsa]
        if britt != 'All': dff = dff[dff['PRODUCTO_BRITT'] == britt]
        if proveedor != 'All': dff = dff[dff['NOMBRE_COMERCIAL'] == proveedor]

        # 🔸 Filtros finales
        dff['PERIODO'] = dff['PERIODO'].apply(normalizar)
        dff['CLASIFICACION'] = dff['CLASIFICACION'].apply(normalizar)

        periodo = normalizar(periodo)
        clasificacion = normalizar(clasificacion)

        dff = dff[(dff['PERIODO'] == periodo) & (dff['CLASIFICACION'] == clasificacion)]

        total_monto = dff['VALOR_INVENTARIO_ACTUAL'].sum()
        skus = dff['ID_ARTICULO'].nunique()
        unidades = dff['EXISTENCIA_ACTUAL'].sum()
        monto = total_monto
        pct = (monto / total_monto * 100) if total_monto else 0

        return [
            make_card("SKUs", f"{skus:,}"),
            make_card("Unidades", f"{unidades:,.0f}"),
            make_card("Monto", f"${monto:,.2f}"),
            make_card("% del Total", f"{pct:.1f}%")
        ]

    # ==============================================
    # 🔸 CALLBACK 2: Tabla detallada
    # ==============================================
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
    def update_tabla(pais, bodega, categoria, subcat, codArt, digsa, britt, proveedor, clasificacion, periodo):
        dff = df.copy()

        # 🔸 Normalizar texto
        dff['PERIODO'] = dff['PERIODO'].apply(normalizar)
        dff['CLASIFICACION'] = dff['CLASIFICACION'].apply(normalizar)

        periodo = normalizar(periodo)
        clasificacion = normalizar(clasificacion)

        print("🔍 Filtros aplicados:")
        print(f"PERIODO seleccionado: {periodo}")
        print(f"CLASIFICACION seleccionada: {clasificacion}")
        print("Valores únicos en DF:", dff['PERIODO'].unique(), dff['CLASIFICACION'].unique())

        # 🔸 Aplicar filtros dinámicos
        if pais != 'All': dff = dff[dff['PAIS_CIA'] == pais]
        if bodega != 'All': dff = dff[dff['BODEGA'] == bodega]
        if categoria != 'All': dff = dff[dff['CATEGORIA'] == categoria]
        if subcat != 'All': dff = dff[dff['SUBCATEGORIA'] == subcat]
        if codArt != 'All': dff = dff[dff['COD_ARTICULO_DESCRIPCION'] == codArt]
        if digsa != 'All': dff = dff[dff['PROVEEDOR_DIGSA'] == digsa]
        if britt != 'All': dff = dff[dff['PRODUCTO_BRITT'] == britt]
        if proveedor != 'All': dff = dff[dff['NOMBRE_COMERCIAL'] == proveedor]

        # 🔸 Filtro adicional final
        dff = dff[(dff['PERIODO'] == periodo) & (dff['CLASIFICACION'] == clasificacion)]

        if dff.empty:
            print("⚠️ No se encontraron datos con los filtros aplicados.")
            return html.P(
                "No hay datos para los filtros seleccionados.",
                style={'textAlign': 'center', 'color': '#777'}
            )

        # ==============================================
        # 🔸 Configurar tabla AgGrid
        # ==============================================
        column_defs = [
            {"headerName": "País", "field": "PAIS_CIA", "rowGroup": True, "hide": True},
            {"headerName": "Categoría", "field": "CATEGORIA", "rowGroup": True, "hide": True},
            {"headerName": "Subcategoría", "field": "SUBCATEGORIA", "rowGroup": True, "hide": True},
            {"headerName": "Artículo", "field": "COD_ARTICULO_DESCRIPCION"},
            {"headerName": "Existencias", "field": "EXISTENCIA_ACTUAL", "aggFunc": "sum"},
            {"headerName": "Valor Inventario", "field": "VALOR_INVENTARIO_ACTUAL", "aggFunc": "sum"},
            {"headerName": "Stock Mínimo", "field": "STOCK_MIN", "aggFunc": "avg"},
            {"headerName": "Stock Máximo", "field": "STOCK_MAX", "aggFunc": "avg"},
            {"headerName": "Unidades", "field": "UNIDADES", "aggFunc": "sum"},
            {"headerName": "Promedio Diario", "field": "PROMEDIO", "aggFunc": "avg"},
            {"headerName": "Días Inv.", "field": "DIAS_INV", "aggFunc": "avg"},
            {"headerName": "Clasificación", "field": "CLASIFICACION"}
        ]

        grid = dag.AgGrid(
            id="tabla-hierarquica",
            columnDefs=column_defs,
            rowData=dff.to_dict("records"),
            defaultColDef={"resizable": True, "sortable": True, "filter": True, "flex": 1},
            dashGridOptions={
                "animateRows": True,
                "groupIncludeFooter": True,
                "groupIncludeTotalFooter": True,
                "autoGroupColumnDef": {"headerName": "Nivel Jerárquico"},
            },
            enableEnterpriseModules=True,
            className="ag-theme-balham",
            style={"height": "600px", "width": "100%"}
        )

        return html.Div(grid)
