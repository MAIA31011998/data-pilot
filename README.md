# Data Pilot — Análise Inteligente de Dados com Agentes de IA

## O que faz e origem dos dados
Aplicação em Python/Streamlit que analisa a planilha de vendas (`sales.csv`), limpa os dados com pandas, calcula métricas e exibe:
- Painel com receita total, pedidos, ticket médio, clientes únicos, taxa de cancelamento, filtro por categoria e gráfico de receita mensal (Plotly).
- Chat em linguagem natural via OpenRouter + Function Calling (o Python calcula; a IA explica).

## Como instalar, configurar o .env e rodar
1. Clone o repositório.
2. Instale: `pip install -r requirements.txt`
3. Copie `.env.example` para `.env` e preencha `OPENROUTER_API_KEY` e `OPENROUTER_MODEL=openrouter/free`.
4. Rode com `streamlit run app.py`.

## Ferramentas do modelo e melhoria escolhida
- `calcular_metricas(categoria)`: receita total, pedidos, ticket médio, clientes únicos e taxa de cancelamento.
- `receita_media_por_cliente(categoria)`: melhoria escolhida (nova métrica de negócio).
- `top_cinco_cidades()`: top 5 cidades por receita.

## Prints
![Painel](painel.png)
![Chat](chat.png)
