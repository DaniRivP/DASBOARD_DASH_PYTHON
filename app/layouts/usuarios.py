from dash import html
from app.components.card_usuarios import card_usuarios

def layout_usuarios():
    return html.Div([
        html.H2("Administración de Usuarios", style={"textAlign": "center", "marginBottom": "20px"}),
        card_usuarios()
    ])
