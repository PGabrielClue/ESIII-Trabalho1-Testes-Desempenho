# Medição exploratória do Pacote B — 29/11/2026

> **Atenção: NÃO é resultado oficial do teste Locust exigido pelo professor.**
> Medição real e preliminar executada em ambiente isolado do assistente, com a aplicação original `pacote_B/app.py` e requisições HTTP simultâneas pela biblioteca padrão do Python. Não foi utilizado Locust; as condições de máquina são diferentes das da equipe.

## Metodologia
- Endpoints: `GET /api/cursos` (aproximadamente 70%) e `GET /api/cursos/1` (aproximadamente 30%).
- Cada usuário virtual envia requisições e espera entre 0,2 e 0,6 segundos; até 3 segundos de timeout.
- Patamares: 1, 5, 20, 50 e 100 usuários, cerca de **6 segundos cada**, **uma repetição**.
- Validação: status HTTP 200 e campos principais esperados na resposta.
- Não foram executados neste ensaio o cenário de recuperação, os testes Locust, nem o Pacote A.
- p95 calculado pelo método de posto mais próximo; incluiu todas as requisições (inclusive falhas).

| Usuários | Duração real | Requisições | p95 | Falhas | Taxa de falhas | Vazão (req/s) | HTTP 503 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6,41 s | 14 | 44,71 ms | 0 | 0,00% | 2,18 | 0 |
| 5 | 6,40 s | 73 | 37,98 ms | 0 | 0,00% | 11,41 | 0 |
| 20 | 6,49 s | 274 | 71,13 ms | 0 | 0,00% | 42,23 | 0 |
| 50 | 6,61 s | 649 | 122,04 ms | 8 | 1,23% | 98,17 | 8 |
| 100 | 6,69 s | 1.131 | 132,90 ms | 361 | 31,92% | 169,08 | 361 |

## Interpretação preliminar
- Nos patamares de 1, 5 e 20 usuários, não foram observadas falhas durante esse ensaio curto.
- Em 50 usuários, foram registradas 8 respostas 503 (capacidade ocupada), com 1,23% de falhas.
- Em 100 usuários, foram 361 respostas 503, representando 31,92% das requisições.
- A aplicação didática impõe um limite artificial de quatro consultas simultâneas; por isso o erro 503 é esperado em condições de alta concorrência.
- **Não é possível afirmar cumprimento de SLA, estabilidade em 90 segundos ou recuperação em 30 segundos com estes dados.**

## Próxima etapa obrigatória
Executar o Locust com duração e perfis previstos em `README.md`, repetir três vezes por patamar, salvar os arquivos `*_stats.csv`, `*_stats_history.csv` e HTML, além de analisar p95, falhas e recuperação. Executar também os cenários do Pacote A e o sistema anterior da equipe.
