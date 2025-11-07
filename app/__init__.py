from dash import Dash, dcc, html, Input, Output
from app.layouts.lobby import layout_lobby
from app.layouts.dashboard import layout_dashboard
from app.callbacks import dashboard
from app.layouts.usuarios import layout_usuarios
from app.callbacks import usuarios as callbacks_usuarios

def create_app():
    app = Dash(__name__, suppress_callback_exceptions=True)

    username = "drivera"

    # Registrar TODOS los callbacks una sola vez
    callbacks_usuarios.register_usuario_callbacks(app)

    app.layout = html.Div([
        dcc.Location(id='url', refresh=False),
        html.Div(id='page-content')
    ])

    @app.callback(
        Output('page-content', 'children'),
        Input('url', 'pathname')
    )
    def display_page(pathname):
        if pathname == "/dashboard":
            return layout_dashboard(username)
        elif pathname == "/usuarios":
            return layout_usuarios()
        else:
            return layout_lobby(username)

    return app

