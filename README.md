# DataPilot

Aplicativo de análise de vendas com **pipeline de tratamento de dados**, **dashboard interativo** e **agente de IA com ferramentas (*tool calling*)** que responde perguntas em português usando apenas os indicadores calculados a partir da base.

Projeto final da trilha **Santander — Dados com Python e IA (DIO)**.

---

## O que o DataPilot faz

1. **Prepara os dados (`src/preprocess.py`):** lê o CSV bruto de vendas, padroniza datas e textos, remove duplicatas, cria as colunas `mes` e `receita` e salva a base tratada em `data_processed/sales_clean.csv`.
2. **Calcula indicadores (`src/metrics.py`):** concentra as regras de negócio de vendas (receita total, pedidos concluídos, produtos vendidos, clientes únicos, ticket médio, taxa de cancelamento e receita mensal).
3. **Exibe o painel (`src/app.py` + `main.py`):** interface com duas páginas no menu lateral (**Painel** e **Converse com os dados**), filtro por categoria, cartões de KPI com minigráfico de tendência e gráfico interativo de receita por mês.
4. **Converse com os dados (`src/llm.py`):** agente conectado ao OpenRouter que decide qual ferramenta Python chamar para responder perguntas em linguagem natural sem inventar números.

## Origem dos dados

A base `data/sales.csv` contém **500 registros fictícios de vendas** fornecidos para fins de estudo na trilha, com informações de pedido, data, produto, categoria, cliente, cidade, canal, quantidade, preço unitário e status.

Após o pré-processamento, o arquivo `data_processed/sales_clean.csv` passa a ter **12 colunas** (adicionando `mes` e `receita`), separado por `;` e com vírgula como separador decimal.

---

## Estrutura do projeto

```text
datapilot/
├── .streamlit/
│   └── config.toml          # Tema escuro customizado do Streamlit
├── data/
│   └── sales.csv            # Base bruta de vendas
├── data_processed/
│   └── sales_clean.csv      # Base tratada pelo pipeline
├── src/
│   ├── app.py               # Páginas Painel e Converse com os dados
│   ├── llm.py               # Agente de IA com tool calling (OpenRouter)
│   ├── metrics.py           # Funções de cálculo das métricas
│   └── preprocess.py        # Script de limpeza e transformação (ETL)
├── .env.example             # Modelo de variáveis de ambiente
├── .gitignore               # Protege .env, .venv e arquivos temporários
├── main.py                  # Ponto de entrada com navegação lateral
├── pyproject.toml           # Metadados e dependências do projeto
└── README.md                # Documentação do projeto
```

---

## Como instalar e rodar

### Pré-requisitos
- Python 3.13 ou superior
- Conta gratuita no [OpenRouter](https://openrouter.ai) para gerar uma chave de API (`OPENROUTER_API_KEY`)

### 1. Clone o repositório e acesse a pasta

```bash
git clone https://github.com/SEU-USUARIO/datapilot.git
cd datapilot
```

### 2. Instale as dependências

```bash
pip install pandas plotly streamlit openrouter python-dotenv
```

### 3. Configure o arquivo `.env`

Copie o arquivo `.env.example` para um novo arquivo chamado `.env` e preencha com sua chave da OpenRouter:

```env
OPENROUTER_API_KEY=sk-or-v1-sua-chave-aqui
OPENROUTER_MODEL=openrouter/free
```

> O arquivo `.env` está listado no `.gitignore` para garantir que sua chave nunca seja enviada ao GitHub.

### 4. Processe os dados

```bash
python src/preprocess.py
```

Esse comando gera `data_processed/sales_clean.csv` a partir de `data/sales.csv`.

### 5. Execute o aplicativo

```bash
python -m streamlit run main.py
```

O navegador abrirá automaticamente em `http://localhost:8501` com as páginas **Painel** e **Converse com os dados**.

---

## Ferramentas (*tools*) do agente de IA

Em vez de enviar toda a tabela no prompt, o agente em `src/llm.py` decide quais funções Python consultar (com limite de `MAX_TOOL_ROUNDS = 3`):

| Ferramenta | Descrição | Funções usadas (`src/metrics.py`) |
| --- | --- | --- |
| `sales_summary` | Retorna os principais indicadores consolidados das vendas | `completed_orders`, `total_revenue`, `total_orders`, `products_sold`, `unique_clients`, `average_ticket_value` |
| `monthly_revenue` | Retorna a receita de pedidos concluídos agrupada por mês | `monthly_revenue` |
| `cancellation_rate` | Retorna a taxa de cancelamento dos pedidos, em percentual | `cancellation_fee` |

## Exemplo de consulta

Pergunta: **"Resuma os principais resultados"**

Resumo retornado com base nos dados processados (`sales_clean.csv`):
- **Receita total:** R\$ 653.416,96
- **Pedidos concluídos:** 295
- **Produtos vendidos:** 890
- **Clientes únicos:** 94
- **Ticket médio:** R\$ 2.214,97
- **Taxa de cancelamento:** 41,0%
- **Maior receita mensal:** dezembro de 2025 (R\$ 85.634,82)
- **Menor receita mensal:** novembro de 2025 (R\$ 39.114,24)

## Melhorias e ajustes aplicados

- **Formatação monetária no padrão brasileiro (`format_brl`):** valores exibidos em `R$ 653.416,96` no painel, alinhados ao CSV salvo com `sep=";"` e `decimal=","`.
- **Fallback gratuito no OpenRouter:** uso de `openrouter/free` como modelo padrão no código e no `.env`, permitindo testar o agente sem custo.
- **Correções de consistência nos cálculos (`src/metrics.py`):** ajuste das colunas `cliente_id` e `pedido_id`, além da conversão `Decimal(str(...))` para evitar erro de tipo com `pandas`/`numpy`.
- **Layout visual do painel:** cartões de KPI em duas colunas (receita total com minigráfico de área + pedidos e ticket médio empilhados) e tema escuro customizado em `.streamlit/config.toml`.
