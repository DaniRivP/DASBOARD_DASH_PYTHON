from dash import html, dcc
import dash_ag_grid as dag
import dash_bootstrap_components as dbc

def card_usuarios():
    return html.Div([

        html.H3("Gestión de Usuarios", style={'color': '#007b8f'}),

        dbc.Row([
            dbc.Col([
                dbc.Label("Username:"),
                dbc.Input(id="input-username", placeholder="Usuario", type="text"),
            ], width=3),

            dbc.Col([
                dbc.Label("Nombre:"),
                dbc.Input(id="input-nombre", placeholder="Nombre completo", type="text"),
            ], width=4),

            dbc.Col([
                dbc.Label("Rol:"),
                dcc.Dropdown(
                    id="dropdown-rol",
                    options=[
                        {"label": "Gerente", "value": "gerente"},
                        {"label": "BI", "value": "bi"},
                        {"label": "Operador", "value": "operador"}
                    ],
                    value="gerente",
                    clearable=False
                )
            ], width=3),

            dbc.Col([
                html.Br(),
                dbc.Button("Guardar", id="btn-guardar-usuario", color="primary", className="mt-1")
            ], width=2)
        ], className="mb-4"),

        html.Div([
            dbc.Button("Refrescar Lista", id="refresh-usuarios", color="secondary", className="mb-2"),

            dag.AgGrid(
    id='tabla-usuarios',
    columnDefs=[
        {"headerName": "ID", "field": "id", "hide": True},
        {"headerName": "Username", "field": "username"},
        {"headerName": "Nombre", "field": "nombre"},
        {"headerName": "Rol", "field": "rol"}
    ],
    dashGridOptions={
        "rowSelection": "single"  # 👈 esta es la forma correcta
    },
    defaultColDef={"resizable": True, "sortable": True, "filter": True, "flex": 1},
    className="ag-theme-balham",
    style={"height": "400px", "width": "100%"},
)
        ])
    ])
