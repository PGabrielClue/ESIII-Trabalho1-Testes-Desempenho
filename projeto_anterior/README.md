# Projeto anterior da equipe — Mini-Prontuário

**Origem:** `Isaac-borges/Atividades-programacao-para-internet-II`, pasta `projeto-base-camadas`, commit `ca4482609cf2a20442fcd4e3acf86a9bcf649a9b`. Os testes são sobre código já desenvolvido na disciplina Programação para Internet II. Não é parte do Pacote A ou B do professor.

## Objetivo e critérios definidos antes da medição

- Aplicação: Express + TypeScript, API de pacientes, SQLite com dados **fictícios**.
- Operações: 90% `GET /api/patients`, 10% `GET /api/health`.
- Verificações: HTTP 200, lista JSON não vazia com `id` inteiro e `name` string; `/api/health` deve devolver `{"status":"ok"}`.
- Pausas: entre 0,3 e 0,8 s.
- Hipótese nominal: **20 usuários simultâneos, p95 ≤ 400 ms e falhas ≤ 1%**. Meta conservadora para consultas pequenas em ambiente didático, definida pela equipe para este experimento, não copiada dos dois pacotes.
- Fases contínuas por repetição: **carga** 20 usuários por 60 s, **estresse** 50 por 60 s, **recuperação** 20 por 60 s; 3 repetições; reiniciar banco e servidor entre repetições.
- A recuperação deve ser verificada na janela de 30 segundos após reduzir 50 → 20 usuários, lendo `*_stats_history.csv`. O p95 agregado de 180 s **não** comprova recuperação.
- Limitações: servidor e gerador de carga no mesmo runner; não mede navegação/UI e não gera cadastros. Falhas de inicialização devem ser documentadas, não contadas como sucesso.
- A fonte original é baixada em commit fixo pelo GitHub Actions para testes reproduzíveis. Os arquivos versionados no repositório de origem continuam pertencendo ao projeto da equipe.

## Execução e resultados

Os testes serão executados pelo workflow `complementos.yml`. Os logs, CSVs e HTMLs ficam em `resultados_complementares/`. **Não registrar números sem rodar.** Ao concluir, os arquivos de resultado serão incorporados ao repositório pelo próprio workflow.

## Critérios de parada e segurança

Apenas `http://127.0.0.1:3000` com dados fictícios. Interromper se houver instabilidade do ambiente ou falhas persistentes graves. Um teste local de carga no GitHub Actions não é equivalente a benchmark de produção.
