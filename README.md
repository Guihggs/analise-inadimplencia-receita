# Inadimplência e receita por trator

Análise em **Python e SQL** de uma associação rural que aluga horas de trator: da planilha bruta aos gráficos.

> **Todos os dados são fictícios**, gerados por `gerar_dados.py`. Nenhum cliente, operador ou valor é real.

## O que a análise mostra
- **Limpeza** (pandas): datas sem ano, horário no lugar do horímetro, grafias diferentes, pagamentos sem data. O resultado é conferido contra um gabarito.
- **Inadimplência** (SQL): saldo por idade da dívida, maiores devedores e parte do faturamento ainda em aberto.
- **Receita por trator** (SQL): faturado, recebido, despesas e valor por hora.

O modelo de dados e as views vêm de um sistema de gestão em PostgreSQL, e foram adaptados para DuckDB.

## Como rodar
```
pip install -r requirements.txt
jupyter notebook analise.ipynb
```
Os CSVs já estão em `dados/`. Para gerá-los de novo: `python gerar_dados.py`.

## Arquivos
| Caminho | Conteúdo |
| --- | --- |
| `analise.ipynb` | A análise completa, já executada |
| `sql/01_tabelas.sql`, `sql/02_views.sql` | Tabelas e views |
| `dados/*_bruto.csv` | Planilha fictícia, com os erros de digitação |
| `dados/gabarito_servicos.csv` | Valores corretos, usados só para medir a limpeza |
| `gerar_dados.py` | Gerador dos dados fictícios |
