# Trabalho 1 — Plano e relatório de desempenho

**Equipe:** Paulo Gabriel, Isaac Borges e Leonardo José (confirmar contribuições reais).  
**Data da execução:** preencher.  
**Ferramentas:** Python, Locust, Flask (A) e servidor HTTP da biblioteca padrão (B).

## 1. Plano de execução

| Item | Pacote A — Matrícula | Pacote B — Minicursos |
|---|---|---|
| Pergunta | Com 100 usuários, a matrícula respeita as metas? | Com 20 usuários, as consultas respeitam as metas? |
| Operações | Oferta (peso 5), matrícula (3), comprovante (2; quando houver matrícula) | Listagem (70%), detalhe (30%) |
| Validação | Status, JSON, disponibilidade e integridade de vagas | Status 200, três cursos e detalhe correto do curso Python |
| Pausa | 1–4 s | 0,2–0,6 s |
| Massa | Matrículas distintas; no máximo 200 alunos definidos | Três cursos didáticos |
| Carga | 100 usuários / 2 minutos | 20 usuários / 90 segundos |
| Estresse | Degraus até 400 usuários | 50 e 100 usuários / 90 segundos |
| Pico | Subida rápida até 200 usuários | Definir, caso exigido |
| Repetições | Três por patamar | Três por patamar |
| SLA | p95 geral até 800 ms, comprovante até 1500 ms, falhas técnicas abaixo de 1%, sem vagas negativas | p95 até 500 ms e falhas até 1% com 20 usuários |
| Parada | Interromper se o computador ficar instável | Interromper se falhas >20% ou p95 >2000 ms persistirem 10 s |

**Atenção:** as proporções são pesos de tarefa e não garantem porcentagem exata em toda execução. No estresse A, usuários acima de 200 apenas consultam ofertas, o que limita conclusões sobre matrículas concorrentes.

## 2. Ambiente (preencher com dados reais)

- Processador / RAM:
- Sistema operacional:
- Python:
- Locust:
- Gerador de carga e servidor na mesma máquina?:
- Data e horário:

## 3. Resultados (não inventar)

Copiar resultados medidos de `resultados/*_stats.csv`, `*_stats_history.csv` e HTML para `relatorios/registro_resultados.csv`. Registrar p95, p50, req/s, número total de requisições, taxa de falhas e limites atendidos, separadamente por cenário e repetição.

| Cenário | Repetição | Usuários | Requisições | p95 (ms) | Falhas (%) | SLA? |
|---|---|---:|---:|---:|---:|---|
| A carga | 1 | 100 | PENDENTE | PENDENTE | PENDENTE | NÃO AVALIADO |
| B carga | 1 | 20 | PENDENTE | PENDENTE | PENDENTE | NÃO AVALIADO |

## 4. Discussão (preencher após testar)

- O desempenho foi aceitável na carga normal?
- Qual endpoint ficou lento primeiro? O p95 ultrapassou os limites?
- Houve 503 sob concorrência no B?
- Houve vagas negativas ou respostas inesperadas no A?
- Quanto tempo o sistema levou para se recuperar do estresse? É preciso acompanhar métricas durante os 30 segundos seguintes, não apenas o p95 agregado.
- Os resultados das três repetições foram consistentes?

## 5. Limitações

Os sistemas são didáticos, usam dados em memória e possuem latências ou limites de concorrência artificiais. Medições feitas na mesma máquina disputam CPU/RAM. Para interpretar estresse com mais de 200 usuários no A, lembrar que nem todos fazem matrículas.

## 6. Sistema desenvolvido anteriormente — PENDENTE

Identificar o sistema anterior da equipe, escolher operações reais, definir metas, programar o teste de carga/estresse e recuperação, executar três repetições e anexar as evidências.

## 7. Conclusão — PENDENTE

Não declarar aprovação ou reprovação sem executar os testes. Descrever os resultados medidos, as limitações e pelo menos uma recomendação de melhoria.
