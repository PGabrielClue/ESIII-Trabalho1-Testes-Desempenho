# Roteiro curto para gravação — Trabalho 1

**Gravar somente após execução e preenchimento dos resultados reais. Cada membro precisa apresentar código que participou de implementar.**

1. **Paulo (abertura):** “Nosso Trabalho 1 analisa desempenho com a ferramenta Locust. Testamos a matrícula do Pacote A e a consulta de minicursos do Pacote B. Observamos o tempo de resposta, o percentil 95 e a taxa de falhas.” Mostrar README e plano.
2. **Paulo (código que deve saber explicar):** abrir `pacote_A/desafio/locustfile_matricula.py`, mostrar `consultar_oferta`, `matricular` e `comprovante`. “Cada usuário consulta oferta; um aluno distinto tenta se matricular uma vez; quem consegue recebe um comprovante. HTTP 409 e 422 indicam regra de negócio, não falha técnica. Checamos status e conteúdo.”
3. **Outro integrante:** mostrar `pacote_B/desafio_locust.py`, os pesos 7/3 e os critérios da resposta.
4. **Outro integrante:** mostrar a execução e relatório real de carga e estresse, comparar p95 com os limites. Dizer quais metas foram realmente atendidas e recomendações.
5. **Equipe:** apresentar teste do projeto anterior, métricas, limitações e conclusão.

**Não dizer que o teste passou sem rodar.** Participação no vídeo não substitui contribuição real de cada membro com código e commits.