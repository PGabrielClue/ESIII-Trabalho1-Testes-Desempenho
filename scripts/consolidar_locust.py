"""Consolida CSVs originais do Locust em tabela de resultados auditável."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PASTAS = [ROOT / "resultados", ROOT / "resultados_complementares"]
COLS = ("cenario", "execucao", "data", "tipo_teste", "usuarios", "ritmo_r",
        "duracao_s", "requisicoes", "p50_ms", "p95_ms", "req_s",
        "falhas_pct", "decisao", "justificativa")


def plano(arquivo):
    n = arquivo.name.removesuffix("_stats.csv")
    base = "_".join(n.split("_")[:-1])
    m = {
      "A_carga": ("desafio_A", 100, 20, 120, "carga"),
      "A_pico": ("desafio_A", 200, 20, 40, "pico"),
      "A_estresse": ("desafio_A", 400, 20, 120, "estresse"),
      "B_inicial": ("desafio_B", 1, 1, 15, "inicial"),
      "B_ref5": ("desafio_B", 5, 1, 90, "referencia"),
      "B_carga20": ("desafio_B", 20, 2, 90, "carga"),
      "B_estresse50": ("desafio_B", 50, 5, 90, "estresse"),
      "B_estresse100": ("desafio_B", 100, 10, 90, "estresse"),
      "B_recuperacao20": ("desafio_B", 20, 2, 90, "recuperacao"),
      "EX_A_carga": ("exemplo_A", 50, 10, 120, "carga"),
      "EX_A_estresse": ("exemplo_A", 250, 25, 300, "estresse"),
      "EX_B_carga20": ("exemplo_B", 20, 2, 90, "carga"),
      "PRONTUARIO_continuo": ("projeto_anterior", 50, 10, 180, "carga_estresse_recuperacao"),
    }
    return m.get(base, ("desconhecido", "", "", "", ""))


def avaliar(base, p95, pct):
    # Os critérios nos exemplos e no projeto são interpretados conforme o cenário.
    if base in ("A_carga", "A_pico", "A_estresse"):
        return ("NAO ATENDE" if p95 > 800 or pct >= 1 else "VERIFICAR COMPROVANTE",
                "SLA A: p95 <= 800ms, comprovante <= 1500ms, erros tecnicos < 1%")
    if base in ("B_carga20", "B_recuperacao20"):
        return ("ATENDE METRICAS AGREGADAS" if p95 <= 500 and pct <= 1 else "NAO ATENDE",
                "SLA B: p95 <= 500ms e falhas <= 1%; recuperacao em 30s nao inferivel de agregado")
    if base == "PRONTUARIO_continuo":
        return ("AVALIAR POR FASE", "p95 agregado mistura carga/estresse/recuperacao")
    if base in ("EX_A_carga", "EX_A_estresse"):
        return ("VERIFICAR SLAS POR ENDPOINT", "Exemplo A: global p95 <= 500ms e falhas <= 1%")
    return ("OBSERVACAO", "Patamar de exploracao ou exemplo; consulte o plano")


def main():
    rel = ROOT / "relatorios"
    rel.mkdir(exist_ok=True)
    entries = []
    for pasta in PASTAS:
        if not pasta.exists():
            continue
        for arq in sorted(pasta.glob("*_stats.csv")):
            with arq.open(encoding="utf-8-sig", newline="") as f:
                dados = list(csv.DictReader(f))
            allrow = next((r for r in dados if r.get("Name") == "Aggregated"), None)
            if not allrow:
                continue
            stem = arq.name.removesuffix("_stats.csv")
            prefix = "_".join(stem.split("_")[:-1])
            grupo, users, rate, dur, kind = plano(arq)
            reqs = int(allrow["Request Count"])
            fails = int(allrow["Failure Count"])
            p95 = float(allrow["95%"])
            p50 = float(allrow["50%"])
            pct = 100.0 * fails / reqs if reqs else 0.0
            decisao, justificativa = avaliar(prefix, p95, pct)
            entries.append(dict(zip(COLS, (
                stem, stem.rsplit("_", 1)[-1], "2026-11-30" if pasta.name == "resultados" else "ver_log",
                kind, users, rate, dur, reqs, round(p50, 2), round(p95, 2),
                round(float(allrow["Requests/s"]), 2), round(pct, 4),
                decisao, justificativa))))
    with (rel / "registro_resultados.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(entries)
    complemento = [x for x in entries if x["cenario"].startswith(("EX_", "PRONTUARIO_"))]
    saida = ["# Execuções complementares — resultados Locust",
             "", "Os valores abaixo são de execuções reais somente quando há CSVs de medição.",
             "Dados de exemplos não são as medições fornecidas pelo professor.",
             "", "| Execução | Requisições | p95 (ms) | Falhas (%) | Observação |",
             "|---|---:|---:|---:|---|"]
    for x in complemento:
        saida.append(f'| {x["cenario"]} | {x["requisicoes"]} | {x["p95_ms"]} | {x["falhas_pct"]}% | {x["decisao"]} |')
    if not complemento:
        saida.append("| — | — | — | — | Sem execuções complementares |")
    saida += ["", "## Metodologia e limitações",
              "- Exemplos resolvidos A: carga (50 usuários, 120 s) e estresse (25 até 250 usuários, degraus de 30 s).",
              "- Exemplo B: busca de livros com 20 usuários por 90 s.",
              "- Mini-Prontuário: 20 usuários por 60 s, 50 por 60 s, retorno a 20 por 60 s, em ciclo contínuo e 3 repetições.",
              "- A métrica global do Mini-Prontuário mistura as três fases; analisar o *_stats_history.csv antes de afirmar cumprimento do tempo de recuperação.",
              "- Todos os sistemas executam no mesmo runner do gerador de carga e podem disputar recursos.",
              "- Erros de execução ou de infraestrutura são registrados nos logs, e não convertidos em aprovação.",
              "", "## Fonte",
              "- Relatórios oficiais originais na pasta `resultados/`.",
              "- Relatórios dos exemplos e do sistema anterior na pasta `resultados_complementares/`.",
              "- Código original do Mini-Prontuário no repositório da equipe (commit fixo descrito em `projeto_anterior/README.md`)."]
    (rel / "complementos_locust.md").write_text("\n".join(saida) + "\n", encoding="utf-8")
    print("Consolidadas", len(entries), "execucoes;", len(complemento), "complementares")


if __name__ == "__main__":
    main()
