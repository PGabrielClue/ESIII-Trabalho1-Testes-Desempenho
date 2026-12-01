# Execuções complementares — resultados Locust

Os valores abaixo são de execuções reais somente quando há CSVs de medição.
Dados de exemplos não são as medições fornecidas pelo professor.

| Execução | Requisições | p95 (ms) | Falhas (%) | Observação |
|---|---:|---:|---:|---|
| EX_A_carga_r1 | 2768 | 71.0 | 0.0% | VERIFICAR SLAS POR ENDPOINT |
| EX_A_estresse_r1 | 18911 | 33.0 | 0.0% | VERIFICAR SLAS POR ENDPOINT |
| EX_B_carga20_r1 | 3929 | 33.0 | 0.0% | OBSERVACAO |
| PRONTUARIO_continuo_r1 | 9686 | 2.0 | 0.0% | AVALIAR POR FASE |
| PRONTUARIO_continuo_r2 | 9717 | 2.0 | 0.0% | AVALIAR POR FASE |
| PRONTUARIO_continuo_r3 | 9689 | 2.0 | 0.0% | AVALIAR POR FASE |

## Metodologia e limitações
- Exemplos resolvidos A: carga (50 usuários, 120 s) e estresse (25 até 250 usuários, degraus de 30 s).
- Exemplo B: busca de livros com 20 usuários por 90 s.
- Mini-Prontuário: 20 usuários por 60 s, 50 por 60 s, retorno a 20 por 60 s, em ciclo contínuo e 3 repetições.
- A métrica global do Mini-Prontuário mistura as três fases; analisar o *_stats_history.csv antes de afirmar cumprimento do tempo de recuperação.
- Todos os sistemas executam no mesmo runner do gerador de carga e podem disputar recursos.
- Erros de execução ou de infraestrutura são registrados nos logs, e não convertidos em aprovação.

## Fonte
- Relatórios oficiais originais na pasta `resultados/`.
- Relatórios dos exemplos e do sistema anterior na pasta `resultados_complementares/`.
- Código original do Mini-Prontuário no repositório da equipe (commit fixo descrito em `projeto_anterior/README.md`).
