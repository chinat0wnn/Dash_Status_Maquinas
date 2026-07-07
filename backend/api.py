from flask import Flask, jsonify
import pandas as pd
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Variavel global para RNF03 (Cache na Memória)
dados_em_memoria = None

def carregar_planilha_na_memoria():
    global dados_em_memoria
    diretorio_atual = os.path.dirname(os.path.abspath(__file__))
    nome_arquivo = "Formatado_maquinas.xlsx"
    caminho_arquivo = os.path.join(diretorio_atual, nome_arquivo)
    
    try:
        df = pd.read_excel(caminho_arquivo)
    except FileNotFoundError:
        # Tentar buscar no diretorio raiz (já que nao moveu)
        caminho_arquivo = os.path.join(os.path.dirname(diretorio_atual), nome_arquivo)
        try:
            df = pd.read_excel(caminho_arquivo)
        except FileNotFoundError:
            return "Arquivo Excel não encontrado."
            
    # Filtrar para IGNORAR "Baixado" e "Em manutenção"
    status_para_ignorar = ['Baixado', 'Em manutenção']
    df_filtrado = df[~df['Status'].isin(status_para_ignorar)].copy()

    # Tratamento de datas e vida útil
    df_filtrado['Garantia_Inicio'] = pd.to_datetime(df_filtrado['Garantia_Inicio'], dayfirst=True, errors='coerce')
    df_filtrado['Vida Útil (meses)'] = pd.to_numeric(df_filtrado['Vida Útil (meses)'], errors='coerce').fillna(36)
    
    df_filtrado['Data_Fim_Depreciacao'] = df_filtrado.apply(
        lambda row: row['Garantia_Inicio'] + pd.DateOffset(months=int(row['Vida Útil (meses)']))
        if pd.notnull(row['Garantia_Inicio']) else pd.NaT, axis=1
    )
    df_filtrado['Garantia_Fim'] = pd.to_datetime(df_filtrado['Garantia_Fim'], dayfirst=True, errors='coerce')

    ANO_ATUAL = 2026

    def categorizar_depreciacao(row):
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

    # Preparar KPIs
    resumo = df_filtrado['Classificacao_Dash'].value_counts().to_dict()
    
    # Preparar dados da tabela
    colunas_tabela = ['Tag', 'Tipo', 'Status', 'Classificacao_Dash']
    if 'Bloco' in df_filtrado.columns:
        colunas_tabela.append('Bloco')
    else:
        df_filtrado['Bloco'] = 'Geral'
        colunas_tabela.append('Bloco')
        
    if 'Prioridade' in df_filtrado.columns:
        df_filtrado['Prioridade'] = pd.to_numeric(df_filtrado['Prioridade'], errors='coerce').fillna(2).astype(int)
        colunas_tabela.append('Prioridade')
    else:
        df_filtrado['Prioridade'] = 2
        colunas_tabela.append('Prioridade')

    # MAPEAMENTO DE DEPARTAMENTO
    map_depto = {
        'Engineering & BI': 'Delivery',
        'Technology': 'Internal IT',
        'DAIA': 'Products',
        'DAIS': 'Products'
    }
    if 'Departamento' in df_filtrado.columns:
        df_filtrado['Departamento'] = df_filtrado['Departamento'].replace(map_depto)
        colunas_tabela.append('Departamento')
    else:
        df_filtrado['Departamento'] = 'Sem Departamento'
        colunas_tabela.append('Departamento')
        
    df_tabela = df_filtrado[colunas_tabela].copy()
    
    # Preencher NaN com string vazia para evitar erros no JSON
    df_tabela = df_tabela.fillna("")
    tabela_records = df_tabela.to_dict(orient='records')
    
    # Extrair listas únicas
    blocos = df_filtrado['Bloco'].dropna().unique().tolist()
    departamentos = df_filtrado['Departamento'].dropna().unique().tolist()
    
    # Resumo de prioridades
    resumo_prioridade = df_filtrado['Prioridade'].value_counts().to_dict()
    
    dados_em_memoria = {
        "kpis": resumo,
        "tabela": tabela_records,
        "blocos": blocos,
        "departamentos": departamentos,
        "prioridades": resumo_prioridade
    }
    return None

# Executar o carregamento assim que o servidor subir
erro_startup = carregar_planilha_na_memoria()

@app.route('/api/dados', methods=['GET'])
def get_dados():
    if erro_startup:
        return jsonify({"erro": erro_startup}), 500
    return jsonify(dados_em_memoria)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
