# Trabalho 1 — Plano e relatório de testes de desempenho

**Equipe:** Paulo Gabriel e Isaac Borges (confirmar eventual terceiro integrante antes da entrega).  
**Origem das medições:** GitHub Actions, execução [#1 — Medir desempenho (Locust)](https://github.com/PGabrielClue/ESIII-Trabalho1-Testes-Desempenho/actions/runs/46338036448), em **30/11/2026 (UTC)**.  
**Ferramentas:** Python 3.11, Locust 2.47.0, Flask (sistema A) e servidor HTTP da biblioteca padrão do Python (sistema B).  
**Situação:** desafios A e B executados em 3 repetições por cenário; exemplos resolvidos e projeto anterior serão registrados separadamente nos resultados complementares.

## 1. Objetivo e hipóteses

Medir tempos de resposta, vazão e taxa de falhas sob carga, pico e estresse; verificar integridade de conteúdo e estimar a capacidade e recuperação dos sistemas. Metas devem ser definidas **antes** da medição.

| Item | Pacote A — Matrícula acadêmica | Pacote B — Minicursos |
|---|---|---|
| Pergunta | 100 usuários por 2 min respeitam as metas de matrícula? | 20 usuários por 90 s consultam os minicursos dentro das metas? |
| Operações | Consultar oferta (peso 5), matricular (3) e obter comprovante (2, quando há matrícula) | Listagem `GET /api/cursos` (70%) e detalhes `GET /api/cursos/1` (30%) |
| Verificações | Status e JSON válidos, vínculo da matrícula ao aluno, comprovante correto e vagas não negativas | Status 200, três minicursos, curso Python e 2 vagas |
| Pausa | 1 a 4 s | 0,2 a 0,6 s |
| Carga | 100 usuários por 2 min | 20 usuários por 90 s |
| Pico | 200 usuários durante 40 s (criação a 20/s) | Não especificado no desafio B |
| Estresse | Degraus de 100 até 400 usuários, 30 s por degrau | 50 e 100 usuários por 90 s |
| Recuperação | Não foi ensaiada separadamente | Após estresse, retorno a 20 usuários por 90 s |
| Repetições | 3 por cenário | 3 por patamar |
| SLA | p95 geral ≤ 800 ms; p95 comprovante ≤ 1.500 ms; falhas técnicas < 1%; sem vagas negativas | A 20 usuários: p95 ≤ 500 ms e falhas ≤ 1%; recuperação em até 30 s |

**Observação:** pesos das tarefas não garantem proporções exatas de requisições, e nem todo usuário consegue gerar comprovante. Os dados são didáticos; 409/422 válidos são regras de negócio, não falhas técnicas.

## 2. Ambiente e reprodutibilidade

- **Ambiente medido:** runner GitHub Actions `ubuntu-latest` em máquina virtual, com servidor e gerador de carga no **mesmo runner**; logo, compartilham CPU, RAM e sistema operacional.
- **Linguagem e ferramenta:** Python 3.11 e Locust 2.47.0. Aplicações executadas apenas em `localhost`.
- **Sistema B:** `ThreadingHTTPServer` e semáforo de capacidade 4, uma restrição didática intencional.
- **Hardware exato do runner:** não registrado na primeira execução; não assumir um número fixo de núcleos ou memória.
- **Evidências originais:** artifact `resultados-locust-ambos-1` da execução #1. Os arquivos `_stats.csv`, `_stats_history.csv`, `_failures.csv`, HTML e logs serão publicados na pasta `resultados/` para consulta no repositório.

## 3. Resultados oficiais dos desafios (3 repetições)

O **p95** é o tempo até o qual 95% das requisições foram respondidas. Os valores abaixo são o p95 de cada repetição; não confundir a média dos percentis com um percentil combinado.

| Cenário | Usuários | p95 r1 / r2 / r3 (ms) | Falhas r1 / r2 / r3 | Decisão |
|---|---:|---|---|---|
| A — Carga | 100 | 3.300 / 6.200 / 7.500 | 0 / 1 / 2 | **Não atende** ao p95 geral |
| A — Pico | 200 | 3.100 / 3.600 / 3.500 | 0 / 0 / 0 | **Não atende** ao p95 geral |
| A — Estresse | até 400 | 6.600 / 10.000 / 4.700 | 48 / 308 / 143 | **Não atende**; falhas acima do limite nas repetições 2 e 3 |
| B — Inicial | 1 | 33 / 33 / 33 | 0 / 0 / 0 | Verificação inicial |
| B — Referência | 5 | 32 / 32 / 32 | 0 / 0 / 0 | Referência |
| B — Carga nominal | 20 | 33 / 33 / 33 | 0 / 0 / 0 | **Atende** p95 e falhas |
| B — Estresse 1 | 50 | 67 / 68 / 69 | 0 / 0 / 1 | Uma falha observada |
| B — Estresse 2 | 100 | 130 / 130 / 130 | 5.159 / 5.199 / 5.182 | **Não atende** ao critério de falhas de referência (~31%) |
| B — Recuperação | 20 | 33 / 33 / 33 | 0 / 0 / 0 | Retorno a valores normais; prazo exato não comprovado |

No total, foram **27 execuções e 135.302 requisições**. Para dados por endpoint, percentis, vazão e taxas percentuais por execução, consultar `relatorios/registro_resultados.csv` após a consolidação automática e os CSVs originais.

## 4. Discussão e interpretação

### Pacote A

Nenhum cenário atingiu o SLA geral de 800 ms. O gargalo foi `GET /api/matriculas/[id]/comprovante`: na execução **A_carga_r1**, seu p95 ficou em **4.100 ms**, enquanto a oferta ficou em **23 ms** e o POST de matrícula em **62 ms**. Em estresse, o comprovante chegou a p95 de **10.000 ms**, com erros de transporte/timeout registrados como HTTP 0 nos logs. O código usa exclusão mútua na geração de comprovantes, o que contribui para fila e espera. A verificação do Locust relatou **zero vagas negativas**.

As 200 identidades de alunos são um limite do cenário: acima de 200 usuários virtuais, os excedentes só consultam a oferta. Portanto o estágio de 400 usuários **não equivale** a 400 matrículas concorrentes.

**Recomendação:** remover ou reduzir a região crítica da geração do comprovante, avaliar processamento assíncrono/filas e repetir as medições para conferir a melhoria.

### Pacote B

O patamar nominal de 20 usuários cumpriu as duas metas em três execuções: **33 ms de p95 e 0 falhas**. Em 50 usuários apareceu uma falha entre as três execuções. Com 100 usuários, a taxa de falhas foi **31,15%, 31,34% e 31,25%**, principalmente respostas **503** de capacidade ocupada. O p95 permaneceu em 130 ms, mas **baixa latência das respostas recebidas não compensa as requisições rejeitadas**.

Em nova execução com 20 usuários, o p95 retornou a 33 ms e não ocorreram falhas. No entanto, houve encerramento, reset e nova geração de usuários entre estresse e recuperação; portanto **não foi possível medir com rigor a janela de 30 segundos** após a retirada de carga.

**Recomendação:** revisar limites de concorrência, capacidade de processamento e estratégia de fila/bloqueio; avaliar testes mais longos e monitoramento de recursos.

## 5. Limitações

- Ambiente CI pode variar em CPU, RAM e processos vizinhos; não generalizar as medições para produção ou para o notebook da equipe.
- O servidor e a carga foram executados no mesmo host, disputando recursos.
- A execução automatizada continuou registrando evidências mesmo quando houve reprovação de SLA; o ícone verde do Actions não indica aprovação de todos os testes.
- O critério de parada por falhas acima de 20% durante 10 s não foi automatizado na primeira execução.
- Não é possível afirmar recuperação em 30 s sem uma sequência temporal contínua e controlada.

## 6. Exemplos resolvidos e projeto anterior

A equipe deve executar o exemplo da **Semana do Cliente (A)**, o exemplo do **catálogo de livros (B)** e um sistema anterior. O sistema escolhido para o último é o **Mini-Prontuário** (API de pacientes feita em Programação para Internet II), com repositório de origem [Isaac-borges/Atividades-programacao-para-internet-II](https://github.com/Isaac-borges/Atividades-programacao-para-internet-II/tree/ca4482609cf2a20442fcd4e3acf86a9bcf649a9b/projeto-base-camadas). Os resultados desses testes **somente devem ser registrados após execução**, em `relatorios/complementos_locust.md`.

## 7. Conclusão

Os desafios A e B foram medidos e suas principais limitações identificadas: **latência excessiva dos comprovantes na matrícula** e **rejeições 503 em alta concorrência na consulta de minicursos**. A documentação inclui hipóteses, metas, dados e limitações. A comparação com os exemplos e o sistema anterior complementa a atividade. O relatório PDF e o vídeo serão preparados posteriormente.
