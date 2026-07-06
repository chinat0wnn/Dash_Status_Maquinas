import dash
from dash import dcc, html, dash_table
import pandas as pd
import plotly.express as px
import os # <-- Adicionamos essa biblioteca para lidar com caminhos de arquivos

# 1. CARREGAR E TRATAR OS DADOS
# Descobre automaticamente a pasta exata onde este script Python está salvo
diretorio_atual = os.path.dirname(os.path.abspath(__file__))
nome_arquivo = "Formatado_maquinas.xlsx"
caminho_arquivo = os.path.join(diretorio_atual, nome_arquivo)

try:
    # Tenta ler o arquivo
    df = pd.read_excel(caminho_arquivo)
    print("Planilha carregada com sucesso!")
except FileNotFoundError:
    # Se ainda der erro, tenta com duplo .xlsx (muito comum no Windows ocultar a extensão)
    caminho_alternativo = caminho_arquivo + ".xlsx"
    try:
        df = pd.read_excel(caminho_alternativo)
        print("Planilha carregada com sucesso! (O Windows tinha ocultado a extensão)")
    except FileNotFoundError:
        print(f"\n[ERRO FATAL] O Python olhou na pasta:\n{diretorio_atual}\nE não achou a planilha com o nome:\n{nome_arquivo}")
        print("\nVerifique se o nome do arquivo na pasta está idêntico, letra por letra.")
        exit()

# Filtrar para IGNORAR "Baixado" e "Em manutenção"
status_para_ignorar = ['Baixado', 'Em manutenção']
# ... o resto do seu código continua igual a partir daqui ...
df_filtrado = df[~df['Status'].isin(status_para_ignorar)].copy()

# Converter a coluna 'Garantia_Inicio' para formato de Data válido (com dayfirst=True para formato BR)
df_filtrado['Garantia_Inicio'] = pd.to_datetime(df_filtrado['Garantia_Inicio'], dayfirst=True, errors='coerce')

# Converter 'Vida Útil (meses)' para número (preenche com 36 meses caso esteja em branco)
df_filtrado['Vida Útil (meses)'] = pd.to_numeric(df_filtrado['Vida Útil (meses)'], errors='coerce').fillna(36)

# Calcular a Data de Término da Depreciação (Garantia_Inicio + Vida Útil em meses)
df_filtrado['Data_Fim_Depreciacao'] = df_filtrado.apply(
    lambda row: row['Garantia_Inicio'] + pd.DateOffset(months=int(row['Vida Útil (meses)']))
    if pd.notnull(row['Garantia_Inicio']) else pd.NaT, axis=1
)

# Converter a coluna 'Garantia_Fim' para formato de Data válido
df_filtrado['Garantia_Fim'] = pd.to_datetime(df_filtrado['Garantia_Fim'], dayfirst=True, errors='coerce')

# Definir o ano atual de referência (2026)
ANO_ATUAL = 2026

# Função para classificar o status de cada máquina no Dash
def categorizar_depreciacao(row):
    # Verifica se a data atual ainda é menor ou igual a data do final da garantia
    if pd.notnull(row['Garantia_Fim']) and row['Garantia_Fim'] >= pd.Timestamp.now():
        return 'Na Garantia'
    
    data_fim = row['Data_Fim_Depreciacao']
    if pd.isnull(data_fim):
        return 'Sem Data Registrada'
    elif data_fim.year < ANO_ATUAL:
        return 'Já Depreciada'
    elif data_fim.year == ANO_ATUAL:
        return 'Deprecia este Ano'
    else:
        return 'Fora de depreciação'

df_filtrado['Classificacao_Dash'] = df_filtrado.apply(categorizar_depreciacao, axis=1)

# Contagem de ativos por categoria para alimentar os Cards
resumo = df_filtrado['Classificacao_Dash'].value_counts()

# 2. CONSTRUIR O GRÁFICO VISUAL (Plotly)
fig_pizza = px.pie(
    df_filtrado, 
    names='Classificacao_Dash', 
    title='Distribuição da Depreciação dos Ativos',
    color='Classificacao_Dash',
    color_discrete_map={
        'Já Depreciada': '#EF553B',       # Vermelho
        'Deprecia este Ano': '#FECB52',   # Amarelo/Laranja
        'Fora de depreciação': '#00CC96', # Verde
        'Na Garantia': '#1f77b4',         # Azul
        'Sem Data Registrada': '#A3A3A3'  # Cinza
    }
)

# 3. ESTRUTURA DA INTERFACE WEB (Dash)
app = dash.Dash(__name__)

app.layout = html.Div(style={'fontFamily': 'Segoe UI, Arial, sans-serif', 'padding': '30px', 'backgroundColor': '#f9f9f9'}, children=[
    html.H1("Painel de Controle: Depreciação de Máquinas", style={'textAlign': 'center', 'color': '#333', 'marginBottom': '30px'}),
    
    # Seção de Indicadores Rápidos (Cards de KPI)
    html.Div(style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': '40px'}, children=[
        html.Div([
            html.H4("Já Depreciadas", style={'margin': '0', 'color': '#666'}), 
            html.H2(resumo.get('Já Depreciada', 0), style={'color': '#EF553B', 'margin': '10px 0 0 0', 'fontSize': '36px'})
        ], style={'textAlign': 'center', 'background': 'white', 'padding': '20px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.05)', 'width': '22%'}),
        
        html.Div([
            html.H4("Depreciam em 2026", style={'margin': '0', 'color': '#666'}), 
            html.H2(resumo.get('Deprecia este Ano', 0), style={'color': '#FECB52', 'margin': '10px 0 0 0', 'fontSize': '36px'})
        ], style={'textAlign': 'center', 'background': 'white', 'padding': '20px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.05)', 'width': '22%'}),
        
        html.Div([
            html.H4("Fora de Depreciação", style={'margin': '0', 'color': '#666'}), 
            html.H2(resumo.get('Fora de depreciação', 0), style={'color': '#00CC96', 'margin': '10px 0 0 0', 'fontSize': '36px'})
        ], style={'textAlign': 'center', 'background': 'white', 'padding': '20px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.05)', 'width': '22%'}),
        
        html.Div([
            html.H4("Na Garantia", style={'margin': '0', 'color': '#666'}), 
            html.H2(resumo.get('Na Garantia', 0), style={'color': '#1f77b4', 'margin': '10px 0 0 0', 'fontSize': '36px'})
        ], style={'textAlign': 'center', 'background': 'white', 'padding': '20px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.05)', 'width': '22%'})
    ]),
    
    # Grid: Gráfico à esquerda e Tabela à direita
    html.Div(style={'display': 'flex', 'gap': '30px'}, children=[
        # Container do Gráfico
        html.Div([
            dcc.Graph(figure=fig_pizza)
        ], style={'width': '45%', 'background': 'white', 'padding': '15px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.05)'}),
        
        # Container da Tabela Detalhada
        html.Div([
            html.H3("Lista Detalhada de Ativos (Filtrados)", style={'color': '#444', 'marginTop': '0'}),
            dash_table.DataTable(
                data=df_filtrado[['Tag', 'Tipo', 'Status', 'Classificacao_Dash']].to_dict('records'),
                columns=[{"name": i, "id": i} for i in ['Tag', 'Tipo', 'Status', 'Classificacao_Dash']],
                page_size=10,
                style_cell={'padding': '10px', 'fontFamily': 'Segoe UI, Arial', 'fontSize': '13px', 'textAlign': 'left'},
                style_header={'backgroundColor': '#f4f4f4', 'fontWeight': 'bold', 'border': '1px solid #ddd'},
                style_data={'border': '1px solid #eee'},
                style_data_conditional=[{
                    'if': {'column_id': 'Classificacao_Dash', 'filter_query': '{Classificacao_Dash} eq "Deprecia este Ano"'},
                    'backgroundColor': '#FFF9E6', 'color': '#8A6D3B'  # Destaca linhas que depreciam este ano em amarelo suave
                }]
            )
        ], style={'width': '55%', 'background': 'white', 'padding': '25px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.05)'})
    ])
])

if __name__ == '__main__':
    app.run(debug=True)