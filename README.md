# Dash Status Máquinas

Este é um projeto para visualização e controle da depreciação de máquinas e equipamentos. Ele utiliza um painel interativo (Dashboard) construído com a biblioteca `dash` e `plotly` do Python.

## Funcionalidades
- Visão geral sobre o status de depreciação e garantias dos ativos.
- Indicadores (Cards) informando as categorias: "Já Depreciadas", "Depreciam este ano", "Fora de Depreciação" e "Na Garantia".
- Gráfico de pizza mostrando a distribuição.
- Tabela interativa detalhada dos ativos não baixados e não em manutenção.

## Pré-requisitos e Execução

As seguintes bibliotecas Python são necessárias para rodar o painel:
- `dash`
- `pandas`
- `plotly`
- `openpyxl` (para a leitura de planilhas Excel)

Para instalar as dependências, execute:
```bash
pip install dash pandas plotly openpyxl
```

Após instalar as dependências, para rodar o painel:
```bash
python Dash_status.py
```
O painel estará disponível localmente, em geral no endereço `http://127.0.0.1:8050/`.

## Formatando Outras Planilhas para o Projeto

Para que o script funcione corretamente com outras planilhas, a sua planilha Excel (`.xlsx`) precisa seguir a estrutura de colunas e nomes exatos esperados pelo código. 

### Colunas Obrigatórias

Sua planilha **precisa** ter as seguintes colunas (a ordem das colunas não importa, mas os nomes devem ser **idênticos**):

- **`Tag`**: O identificador único da máquina (Ex: `M-01`, `EQ-1002`).
- **`Tipo`**: O tipo de equipamento (Ex: `Torno CNC`, `Fresa`).
- **`Status`**: O status atual do equipamento.
  - *Nota:* Equipamentos com o status `Baixado` ou `Em manutenção` são ignorados no painel.
- **`Garantia_Inicio`**: A data de início da garantia (formato dd/mm/aaaa, ex: `01/05/2023`).
- **`Vida Útil (meses)`**: Número inteiro indicando a vida útil em meses (Ex: `36`, `60`). 
  - *Nota:* Se deixado em branco, o script assume o padrão de 36 meses.
- **`Garantia_Fim`**: A data de término da garantia (formato dd/mm/aaaa, ex: `01/05/2024`).

### Uso do Template

Na raiz deste projeto você encontra o arquivo `template_maquinas.xlsx`. Você pode utilizá-lo como base para preencher os dados dos seus ativos e, em seguida, salvar na mesma pasta do projeto. 

**Importante:** Por padrão, o script busca o arquivo com o nome `Formatado_maquinas.xlsx`. Se quiser usar o seu próprio arquivo, renomeie-o para `Formatado_maquinas.xlsx` e coloque-o na mesma pasta do script `Dash_status.py`, ou altere a variável `nome_arquivo` no arquivo `Dash_status.py` para o nome do arquivo da sua planilha.
