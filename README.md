# Dash Status Máquinas

Este é um projeto para visualização e controle da depreciação de máquinas e equipamentos. Ele utiliza um painel interativo (Dashboard) construído com a biblioteca `dash` e `plotly` do Python.

## Funcionalidades
- Visão geral sobre o status de depreciação e garantias dos ativos.
- Filtros dinâmicos em cascata por Bloco e Departamento (com mapeamento e unificação automática no backend).
- Indicadores (Cards) informando as categorias e resumo em "Semaforo" das prioridades (0, 1 e 2).
- Tabela interativa detalhada dos ativos.

## Nova Arquitetura Cloud (Azure)
O projeto foi refatorado para uma arquitetura "Serverless" ideal para o plano Free do Azure:
- **Frontend (Azure Static Web Apps):** Todo o visual (`index.html`, JS, CSS) vive na pasta `frontend/`. Não depende de servidor e consulta a API via `fetch`.
- **Backend (Azure App Service):** A API em Python (`api.py`) foi movida para a pasta `backend/`. Ela lê a planilha *uma única vez* na inicialização (cache em RAM) para máxima performance, servindo apenas JSON na rota `/api/dados`.

## Pré-requisitos e Execução

As seguintes bibliotecas Python são necessárias para rodar o backend da API:
- `flask`
- `flask-cors`
- `pandas`
- `openpyxl`

Para instalar as dependências, execute no terminal:
```bash
pip install flask flask-cors pandas openpyxl
```

### Como rodar localmente:
1. Inicie a API do backend:
```bash
python backend/api.py
```
*(A API ficará rodando em `http://127.0.0.1:5000/`)*

2. Com a API rodando, abra o arquivo `frontend/index.html` diretamente no seu navegador, ou utilize extensões como o "Live Server" do VSCode.

---

*(Nota: O arquivo `Dash_status.py` é o script legado da versão antiga e não é mais utilizado na arquitetura atual).*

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
