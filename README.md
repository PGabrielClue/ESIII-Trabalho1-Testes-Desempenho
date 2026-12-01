# Engenharia de Software III — Trabalho 1: Testes de desempenho

Implementação em **Python + Locust**, com base no guia do professor (fornecido separadamente no ZIP da disciplina).

## Conteúdo

- `pacote_A/app/app.py` — sistema didático A, original do professor.
- `pacote_A/exemplo_professor/` — exemplo resolvido (código de referência; relatórios HTML originais estão no ZIP da disciplina e **não são medições nossas**).
- `pacote_A/desafio/locustfile_matricula.py` — **desafio A implementado** (oferta, matrícula, comprovante; carga/pico/estresse).
- `pacote_B/app.py` e `web/` — sistema B original do professor.
- `pacote_B/exemplo_professor.py` — exemplo resolvido B, consulta de livros.
- `pacote_B/desafio_locust.py` — **desafio B implementado** (70% listagem, 30% detalhe).
- `relatorios/` — plano e registro **a preencher com resultados reais**.
- `modelos_professor/` — modelos de relatório e planilha em formato editável. A cópia em PDF do guia não foi publicada.
- `roteiro_video.md` — sugestões de fala.

## Preparação (Windows 11, PowerShell)

Abra PowerShell **na pasta deste README**, execute:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se a ativação estiver bloqueada, use `cmd` e `.venv\Scripts\activate.bat` ou chame `.venv\Scripts\python.exe` diretamente.

### Subir o Pacote A (terminal 1)

```powershell
.\.venv\Scripts\Activate.ps1
python pacote_A/app/app.py
```

Teste visual: <http://localhost:5000>.

### Rodar o desafio A (terminal 2)

```powershell
.\.venv\Scripts\Activate.ps1
Invoke-RestMethod -Method Post http://localhost:5000/api/admin/reset
$env:TIPO_TESTE="carga"
python -m locust -f pacote_A/desafio/locustfile_matricula.py --host http://localhost:5000 --headless --csv resultados/A_carga_r1 --html resultados/A_carga_r1.html
```

Para `pico` e `estresse`: **zere novamente os dados**, altere `$env:TIPO_TESTE` e use outro prefixo/HTML. Repita os cenários com nomes `r1`, `r2`, `r3`. O perfil Locust define duração e quantidade de usuários, portanto não acrescente `-u/-r/-t` para o A. Repetições mudam a medição; nunca use relatórios prontos como resultados da equipe.

### Subir o Pacote B (terminal 3)

```powershell
.\.venv\Scripts\Activate.ps1
python pacote_B/app.py
```

Teste visual: <http://127.0.0.1:8000>.

### Exemplo resolvido B (terminal 4)

```powershell
python -m locust -f pacote_B/exemplo_professor.py --host http://127.0.0.1:8000 --headless -u 20 -r 2 -t 90s --stop-timeout 5s --csv resultados/B_exemplo_r1 --html resultados/B_exemplo_r1.html
```

### Desafio B (terminal 4)

```powershell
python -m locust -f pacote_B/desafio_locust.py --host http://127.0.0.1:8000 --headless -u 1 -r 1 -t 15s --csv resultados/B_inicial_r1 --html resultados/B_inicial_r1.html
python -m locust -f pacote_B/desafio_locust.py --host http://127.0.0.1:8000 --headless -u 5 -r 1 -t 90s --csv resultados/B_ref5_r1 --html resultados/B_ref5_r1.html
python -m locust -f pacote_B/desafio_locust.py --host http://127.0.0.1:8000 --headless -u 20 -r 2 -t 90s --csv resultados/B_carga20_r1 --html resultados/B_carga20_r1.html
python -m locust -f pacote_B/desafio_locust.py --host http://127.0.0.1:8000 --headless -u 50 -r 5 -t 90s --csv resultados/B_estresse50_r1 --html resultados/B_estresse50_r1.html
python -m locust -f pacote_B/desafio_locust.py --host http://127.0.0.1:8000 --headless -u 100 -r 10 -t 90s --csv resultados/B_estresse100_r1 --html resultados/B_estresse100_r1.html
python -m locust -f pacote_B/desafio_locust.py --host http://127.0.0.1:8000 --headless -u 20 -r 2 -t 90s --csv resultados/B_recuperacao20_r1 --html resultados/B_recuperacao20_r1.html
```

**Repita os patamares 3 vezes**, alterando o sufixo r1 para r2 e r3; mantenha a recuperação imediatamente após o estresse. Para afirmar que recuperou em até 30 s, **analise as métricas ao longo do tempo** dos CSVs gerados; um p95 agregado de 90s sozinho não demonstra o prazo de 30s. O servidor B limita propositalmente a 4 consultas simultâneas e pode retornar 503. Isso conta como falha sob carga.

**Parada de segurança:** monitore uso de CPU/RAM e falhas durante estresse B; interrompa se a máquina ficar instável, se falhas >20% por 10 s, ou se p95 >2000 ms por 10 s. `Ctrl+C` encerra o teste. **Só use localhost ou sistema com autorização escrita.**

## Como interpretar os relatórios

- `*_stats.csv`: requisições, falhas, tempo mediano e p95 por endpoint.
- `*_stats_history.csv`: evolução das métricas ao longo do tempo.
- HTML: gráficos e quadro geral. Compare com SLAs do plano.
- Pacote A: `409/422` válidos contam como regras corretas, separados de falhas técnicas; a validação de vagas negativas é feita nas consultas de oferta.
- Pacote B: os pesos das tarefas são probabilidades, e podem não dar exatamente 70/30 em uma execução curta.

## Estado da publicação e pendências obrigatórias antes da entrega

1. **Projeto anterior:** adicionar e executar testes de carga/estresse/recuperação sobre sistema que vocês já desenvolveram no curso, com metas justificadas e 3 repetições. Este projeto não veio no ZIP do professor; precisa ser fornecido pela equipe.
2. Fazer as execuções e anexar evidências reais + preencher `relatorios/plano_e_relatorio.md` e `relatorios/registro_resultados.csv`.
3. Registrar os nomes da equipe, ambiente, limitações e participação de código de todos.
4. Gravar vídeo mostrando código, execução e resultados, com os 3 integrantes.

**Estado atual:** código principal dos sistemas didáticos, exemplos e desafios A/B publicados; execução real, validação de SLAs e projeto anterior **pendentes**. O guia do professor em PDF e os relatórios HTML de referência do exemplo A não foram publicados aqui. Não foram geradas medições fictícias.

## Execuções oficiais e evidências — 2026-12-01

- [Execução oficial de 27 cenários Locust (GitHub Actions #1)](https://github.com/PGabrielClue/ESIII-Trabalho1-Testes-Desempenho/actions/runs/46338036448) — 135.302 requisições e três repetições por cenário dos desafios A e B.
- [Plano e relatório de desempenho preenchido](relatorios/plano_e_relatorio.md) — hipóteses, parâmetros, interpretação e limitações.
- [Análise detalhada das execuções dos desafios](relatorios/analise_locust_oficial_2026-11-30.md).
- [Workflow complementar](.github/workflows/complementos.yml) — baixa os CSVs/HTMLs reais do Actions anterior, executa os exemplos resolvidos e três ciclos contínuos de carga/estresse/recuperação do projeto anterior da equipe, gera `relatorios/registro_resultados.csv` e publica os arquivos de evidência no GitHub.
- [Plano e código do teste do projeto anterior](projeto_anterior/README.md) — Mini-Prontuário de Programação para Internet II, usando o commit fixo `ca4482609cf2a20442fcd4e3acf86a9bcf649a9b` da equipe.
- [Execução complementar e situação atual](https://github.com/PGabrielClue/ESIII-Trabalho1-Testes-Desempenho/actions/workflows/complementos.yml). **Verifique o status dessa execução antes de considerar os resultados complementares concluídos.**

Os resultados HTML e CSV oficiais são gerados por execução e só devem ser interpretados como concluídos se os logs comprovarem a medição. O workflow pode encontrar erros no sistema anterior ou em dependências; isso requer correção, não criação de resultados fictícios. O relatório final PDF e a apresentação em vídeo são entregas separadas.
