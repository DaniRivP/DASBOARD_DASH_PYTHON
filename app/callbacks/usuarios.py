import dash  # ✅ Importar módulo principal para usar dash.no_update
from dash import Input, Output, State, ctx, html, dcc
import pandas as pd
import dash_bootstrap_components as dbc
from app.data.usuarios import obtener_usuarios, agregar_usuario, actualizar_usuario

def register_usuario_callbacks(app):

    @app.callback(
        Output('tabla-usuarios', 'rowData'),
        Input('refresh-usuarios', 'n_clicks'),
        prevent_initial_call=False
    )
    def cargar_usuarios(n):
        try:
            df = obtener_usuarios()
            print("[DEBUG] DF:\n", df.head())  # 👈 Imprimí los datos
            return df.to_dict('records')
        except Exception as e:
            print("[ERROR]", str(e))
        return []

    @app.callback(
        Output('input-username', 'value'),
        Output('input-nombre', 'value'),
        Output('dropdown-rol', 'value'),
        Input('tabla-usuarios', 'selectedRows'),
    )
    def cargar_usuario_seleccionado(filas):
        if filas:
            usuario = filas[0]
            return usuario['username'], usuario['nombre'], usuario['rol']
        return '', '', 'gerente'

    @app.callback(
        Output('tabla-usuarios', 'data', allow_duplicate=True),
        Input('btn-guardar-usuario', 'n_clicks'),
        State('input-username', 'value'),
        State('input-nombre', 'value'),
        State('dropdown-rol', 'value'),
        State('tabla-usuarios', 'selectedRows'),
        prevent_initial_call='initial_duplicate'
    )
    def guardar_usuario(n_clicks, username, nombre, rol, seleccionados):
        if not username or not nombre:
            return dash.no_update

        if seleccionados:
            id_usuario = seleccionados[0]['id']
            actualizar_usuario(id_usuario, username, nombre, rol)
        else:
            agregar_usuario(username, nombre, rol)

        df = obtener_usuarios()
        return df.to_dict('records')
