# Análise dos resultados oficiais — Trabalho 1 (Locust)

**Fonte:** artifact `resultados-locust-ambos-1.zip`, execução de GitHub Actions concluída em 30/11/2026 (UTC). **Ferramenta:** Locust 2.47.0, Python 3.11, runner Ubuntu do GitHub. São medições reais desse ambiente, não medições em máquina local.

## Cobertura
Foram analisadas **27 execuções**, totalizando **135.302 requisições**: 9 execuções do desafio A (3 perfis × 3 repetições) e 18 do desafio B (6 patamares × 3 repetições). Os arquivos HTML, CSV e logs estão no artifact da execução. **Não constam nele** os testes do exemplo resolvido A, exemplo resolvido B ou do projeto anterior da equipe.

## Síntese dos resultados

Valores de p95 abaixo são **médias dos três p95 de cada repetição**, e não percentis combinados de todas as requisições.

| Pacote e cenário | p95 médio (ms) | Falhas por execução | Vazão média (req/s) |
|---|---:|---|---:|
| A — carga (100 usuários) | 5.667 | 0; 1; 2 | 20,7 |
| A — pico (200 usuários) | 3.400 | 0; 0; 0 | 42,1 |
| A — estresse (até 400 usuários) | 7.100 | 48; 308; 143 | 48,9 |
| B — inicial (1 usuário) | 33 | 0; 0; 0 | 2,3 |
| B — referência (5 usuários) | 32 | 0; 0; 0 | 11,4 |
| B — carga (20 usuários) | 33 | 0; 0; 0 | 43,9 |
| B — estresse (50 usuários) | 68 | 0; 0; 1 | 107,7 |
| B — estresse (100 usuários) | 130 | 5.159; 5.199; 5.182 | 186,1 |
| B — recuperação (20 usuários) | 33 | 0; 0; 0 | 43,9 |

## Pacote A — matrícula acadêmica
**Metas do código:** p95 geral até 800 ms, p95 de comprovante até 1.500 ms, falhas técnicas abaixo de 1% e nenhuma vaga negativa.

- **Carga:** p95 geral = 3.300, 6.200 e 7.500 ms. Embora as taxas de falhas sejam 0%, 0,04% e 0,09%, o limite de latência não foi cumprido.
- **Pico:** p95 geral = 3.100, 3.600 e 3.500 ms; nenhuma falha observada, mas o limite de latência não foi cumprido.
- **Estresse:** p95 geral = 6.600, 10.000 e 4.700 ms; taxas de falhas de 0,80%, 5,39% e 2,41%. Nas duas últimas repetições, o limite de falhas também foi ultrapassado.
- **Principal gargalo:** `GET /api/matriculas/[id]/comprovante`. No teste de carga r1, seu p95 foi **4.100 ms** (meta 1.500 ms), enquanto consultas de disciplinas ficaram em **23 ms** e postagens de matrícula em **62 ms**. No estresse, p95 do comprovante chegou a **10.000 ms**.
- As falhas de estresse foram registradas como **HTTP 0** nos pedidos de comprovante: sinal de erro/timeout de transporte ou conexão, e **não** status HTTP 0 emitido pela aplicação.
- O log registrou **zero vagas negativas detectadas**. Respostas 409 de conflito foram tratadas como regras de negócio corretas quando acompanhadas de mensagem válida.
- **Limitação do desenho:** acima de 200 usuários virtuais, apenas os primeiros 200 têm identidade de aluno para tentar matrícula; os adicionais consultam ofertas. Isso deve constar na interpretação do estresse a 400 usuários.

**Conclusão A:** nenhuma das nove execuções atendeu integralmente às metas. Priorizar análise/otimização da geração serializada de comprovantes e observar a fila, o tempo de espera e os timeouts.

## Pacote B — catálogo de minicursos
- **1, 5 e 20 usuários:** zero falhas nas três repetições de cada patamar e p95 entre 32 e 33 ms.
- **50 usuários:** p95 = 67, 68 e 69 ms; apenas uma falha nas três repetições.
- **100 usuários:** p95 = 130 ms nas três repetições, com **31,15%, 31,34% e 31,25%** de falhas. As falhas são **HTTP 503**, associadas à limitação didática de quatro consultas simultâneas do servidor. **Um p95 baixo não compensa a grande proporção de requisições rejeitadas.**
- **Recuperação (20 usuários):** p95 = 33 ms e nenhuma falha nas três repetições. Os históricos mostram p95 estável em torno de 33 ms logo após alcançar 20 usuários, sugerindo retorno à condição normal.
- **Limitação da recuperação:** os testes de estresse e recuperação são execuções separadas, com intervalo e reset entre elas. Portanto **não é possível provar rigorosamente uma recuperação em até 30 segundos a partir da retirada de carga**, apesar de o cenário de 20 usuários subsequente ter resultado adequado.

**Conclusão B:** o sistema atende corretamente aos patamares menores nas condições medidas, mas **não suporta adequadamente 100 usuários** devido à alta taxa de erros 503.

## Validade, limites e próximos passos
1. O ícone verde do GitHub Actions indica que o **workflow terminou**, não que todas as metas de desempenho foram atingidas (o script registra as reprovações e continua).
2. Os números pertencem a um runner GitHub; registrar configuração do runner, versões, datas e ausência de isolamento completo entre testes conforme disponíveis.
3. A política de parada de segurança (>20% falhas ou p95>2.000 ms por 10 segundos, no B) não foi automatizada no workflow. Para novos testes, incluir monitoramento e cancelamento se necessário.
4. Ainda é necessário executar e documentar **os exemplos resolvidos do professor** e **um sistema anterior da equipe**, se exigidos no guia.
5. Produzir o relatório final em PDF, com plano, evidências de CSV/HTML, critérios, hipóteses, limitações e conclusões, e gravar o vídeo com participação e código de cada integrante.
6. Não confundir os testes exploratórios anteriores (Python sem Locust) com essas medições oficiais.

**Evidências originais:** baixar `resultados-locust-ambos-1` nos Artifacts da execução correspondente no GitHub Actions. Este resumo não substitui os arquivos de resultado.
