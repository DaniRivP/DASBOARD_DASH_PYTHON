from dash import html
import pandas as pd
from app.security.roles import tiene_acceso_total
from app.data.dashboards import obtener_dashboards_usuario
from app.components.card_lobby import make_dashboard_card


def layout_lobby(username):
    is_admin = tiene_acceso_total(username)
    df = obtener_dashboards_usuario(username, is_admin)

    cards = [make_dashboard_card(row['nombre'], row['departamento'], row['ruta_enlace']) for _, row in df.iterrows()]
    dashboard_section = html.Div(cards, style={
        'display': 'flex',
        'flexWrap': 'wrap',
        'gap': '20px',
        'justifyContent': 'center',
        'padding': '40px'
    })

    # Navbar superior
    navbar = html.Div([
        html.Div("Panel de Dashboards", style={
            'fontSize': '24px',
            'color': '#fff',
            'fontWeight': 'bold'
        }),
        html.Div([
            html.A("🔐 Seguridad", href="/usuarios", style={
                'color': '#fff',
                'marginLeft': '20px',
                'fontWeight': 'bold',
                'textDecoration': 'none',
                'border': '1px solid #fff',
                'padding': '6px 12px',
                'borderRadius': '6px'
            })
        ]) if is_admin else None
    ], style={
        'display': 'flex',
        'justifyContent': 'space-between',
        'alignItems': 'center',
        'backgroundColor': '#007b8f',
        'padding': '15px 40px',
        'borderBottom': '4px solid #005b6f',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
    })

    return html.Div([
        navbar,
        dashboard_section
    ])
