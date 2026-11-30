# Plano e Relatório de Teste de Desempenho

Equipe: ____________________   Pacote/Projeto: ____________________   Data: ___/___/____

## 1. Plano (preencher ANTES de executar)

| Item | Preenchimento |
|---|---|
| Pergunta / hipótese | Ex.: "Com 20 usuários, a consulta de cursos atende p95 ≤ 500 ms" |
| Operações testadas e proporção | Ex.: GET /api/cursos 70%, GET /api/cursos/1 30% |
| Verificações de conteúdo | Ex.: status 200, total = 3, nome = Python |
| Think time (pausa entre ações) | Ex.: 0,2 a 0,6 s |
| Massa de dados | Ex.: um aluno diferente por usuário virtual |
| Perfis (usuários, ritmo, duração) | Carga: ___  Estresse: ___  Pico: ___  Recuperação: ___ |
| Repetições | Ex.: 3 por patamar |
| Metas (SLA) | p95 ≤ ___ ms; falhas ≤ ___ %; outras: ___ |
| Critério de parada | Ex.: falhas > 20% por 10 s ou p95 > 2000 ms por 10 s |

## 2. Ambiente

| Item | Valor |
|---|---|
| Processador / memória | |
| Sistema operacional | |
| Python ou JDK (versão) | |
| Ferramenta e versão (Locust/Gatling) | |
| Servidor e gerador de carga na mesma máquina? | |

## 3. Resultados

Preencha `Modelo_Registro_Resultados_Desempenho.csv` com uma linha por execução e
cole aqui a tabela-resumo e os gráficos (p95, req/s e falhas por patamar).

## 4. Análise

- A meta foi atendida em cada teste? Em qual patamar deixou de ser?
- Qual endpoint piora primeiro? A vazão parou de crescer em algum ponto?
- O sistema se recuperou após o estresse? Em quanto tempo?
- As repetições deram resultados parecidos? O que explica as diferenças?

## 5. Limitações e recomendações

- 
