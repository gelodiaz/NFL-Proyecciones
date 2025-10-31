import pandas as pd
from dash import Dash, dcc, html, Input, Output, dash_table

# Nombre de tu archivo de datos
NOMBRE_ARCHIVO = 'NFL Player Stats ProFR v2.xlsx' 

# Nombres exactos de las pestañas de JUGADORES (con columna 'Team')
FICHAS_JUGADORES = [
    'Advanced Passing Table', 
    'Advanced Rushing Table', 
    'Advanced Receiving Table'
]

# ===============================================
# A. CARGA Y PREPARACIÓN DE DATOS
# ===============================================

df_list = []
try:
    # Cargar cada pestaña de jugador y combinar los datos
    for sheet in FICHAS_JUGADORES:
        df_sheet = pd.read_excel(f'data/{NOMBRE_ARCHIVO}', sheet_name=sheet)
        df_sheet['Stat_Type'] = sheet.replace('Advanced ', '').replace(' Table', '')
        df_list.append(df_sheet)
    
    df_combinado = pd.concat(df_list, ignore_index=True)

except Exception as e:
    print(f"ERROR: No se pudo cargar el archivo o las pestañas. {e}")
    df_combinado = pd.DataFrame({'Team': [], 'Player': []})

# Extraer la lista única de equipos usando la columna 'Team'
if 'Team' in df_combinado.columns:
    nombres_equipos = sorted(df_combinado['Team'].unique().tolist())
else:
    nombres_equipos = [] 

# Inicializar la aplicación Dash
app = Dash(__name__)
server = app.server # Esta línea es VITAL para gunicorn (Procfile)

# ===============================================
# B. INTERFAZ GRÁFICA (LAYOUT)
# ===============================================

app.layout = html.Div([
    html.H1("Reporte de Jugadores NFL", style={'textAlign': 'center'}),
    
    # Selector de Equipo 1 (WIDGET 1)
    html.Label("Selecciona el primer equipo:", style={'fontWeight': 'bold'}),
    dcc.Dropdown(
        id='selector-equipo1',
        options=[{'label': i, 'value': i} for i in nombres_equipos],
        value=nombres_equipos[0] if nombres_equipos else None,
    ),

    # Selector de Equipo 2 (WIDGET 2)
    html.Label("Selecciona el segundo equipo:", style={'fontWeight': 'bold', 'marginTop': '15px', 'display': 'block'}),
    dcc.Dropdown(
        id='selector-equipo2',
        options=[{'label': i, 'value': i} for i in nombres_equipos],
        value=nombres_equipos[1] if len(nombres_equipos) > 1 else (nombres_equipos[0] if nombres_equipos else None),
        style={'marginBottom': '30px'}
    ),
    
    # Área de Salida (TABLA)
    html.Div(id='tabla-jugadores-output')
])

# ===============================================
# C. LÓGICA DE FILTRADO (CALLBACK)
# ===============================================

@app.callback(
    Output('tabla-jugadores-output', 'children'),
    [Input('selector-equipo1', 'value'),
     Input('selector-equipo2', 'value')]
)
def filtrar_y_mostrar(equipo1, equipo2):
    equipos_seleccionados = [eq for eq in [equipo1, equipo2] if eq is not None]
    
    if not equipos_seleccionados:
        return html.P("Selecciona los dos equipos para ver los jugadores.")
        
    # Filtrar por la columna 'Team'
    df_filtrado = df_combinado[
        df_combinado['Team'].isin(equipos_seleccionados)
    ].sort_values(by=['Team', 'Player']) 
    
    columnas_a_mostrar = [col for col in ['Team', 'Player', 'Pos', 'Stat_Type', 'G'] if col in df_filtrado.columns]
    
    # Retorna la tabla de Dash
    return html.Div([
        html.H3(f"Jugadores: {', '.join(equipos_seleccionados)}"),
        dash_table.DataTable(
            id='tabla-filtrada',
            columns=[{"name": i, "id": i} for i in columnas_a_mostrar],
            data=df_filtrado.to_dict('records'),
            style_header={'backgroundColor': 'darkblue', 'color': 'white', 'fontWeight': 'bold'},
            style_cell={'textAlign': 'left', 'fontFamily': 'sans-serif'},
            page_action='native',
            page_size=20
        )
    ])

# ===============================================
# D. INICIAR EL SERVIDOR WEB
# ===============================================

if __name__ == '__main__':
    # Usamos esta configuración para la prueba local
    app.run_server(host='0.0.0.0', port=8080, debug=True)