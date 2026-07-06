import pandas as pd
df=pd.read_excel('Formatado_maquinas.xlsx')
status_para_ignorar=['Baixado', 'Em manutenção']
df=df[~df['Status'].isin(status_para_ignorar)].copy()

# Raw Garantia_Inicio values that are turning into NaT
df['Garantia_Inicio_parsed'] = pd.to_datetime(df['Garantia_Inicio'], dayfirst=True, errors='coerce')

df['Vida Útil (meses)'] = pd.to_numeric(df['Vida Útil (meses)'], errors='coerce').fillna(36)
df['Data_Fim_Depreciacao'] = df.apply(lambda r: r['Garantia_Inicio_parsed'] + pd.DateOffset(months=int(r['Vida Útil (meses)'])) if pd.notnull(r['Garantia_Inicio_parsed']) else pd.NaT, axis=1)

ANO_ATUAL=2026
def cat(d): return 'Sem Data Registrada' if pd.isnull(d) else ('Já Depreciada' if d.year < ANO_ATUAL else ('Deprecia este Ano' if d.year == ANO_ATUAL else 'Tranquila'))

df['Classificacao_Dash'] = df['Data_Fim_Depreciacao'].apply(cat)

print("=== CONTAGEM DASH ===")
print(df['Classificacao_Dash'].value_counts())
