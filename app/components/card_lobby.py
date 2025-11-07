# card_lobby.py

from dash import html, dcc

def make_dashboard_card(nombre, depto, enlace):
    return html.Div([
        html.Div([
            html.H4(nombre, style={'marginBottom': '5px', 'color': '#007b8f'}),
            html.P(depto, style={'fontSize': '13px', 'color': '#555'}),
            dcc.Link("Ir al dashboard", href=enlace, style={'color': '#007b8f', 'fontWeight': 'bold'})
        ], style={
            'padding': '20px',
            'borderRadius': '10px',
            'boxShadow': '0 2px 6px rgba(0,0,0,0.1)',
            'backgroundColor': '#f9f9f9',
            'width': '240px',
            'height': '150px',
            'display': 'flex',
            'flexDirection': 'column',
            'justifyContent': 'space-between',
            'textAlign': 'center',
        })
    ])
