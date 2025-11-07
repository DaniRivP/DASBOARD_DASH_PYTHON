from dash import html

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
