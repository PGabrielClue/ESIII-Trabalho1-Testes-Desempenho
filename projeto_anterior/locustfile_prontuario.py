"""Teste de desempenho do Mini-Prontuário: API anterior da equipe.
Origem: Isaac-borges/Atividades-programacao-para-internet-II,
snapshot ca4482609cf2a20442fcd4e3acf86a9bcf649a9b/projeto-base-camadas.

Operações somente leitura: 90% listagem de pacientes e 10% health.
Toda requisição valida status HTTP e conteúdo esperado.
"""
import os
from locust import HttpUser, LoadTestShape, between, task, events

META_P95_MS = 400
META_FALHAS = 0.01


class VisitanteProntuario(HttpUser):
    wait_time = between(0.3, 0.8)

    @task(9)
    def listar_pacientes(self):
        with self.client.get("/api/patients", name="GET /api/patients", catch_response=True, timeout=5) as r:
            if r.status_code != 200:
                r.failure(f"HTTP {r.status_code}")
                return
            try:
                pacientes = r.json()
                if not isinstance(pacientes, list):
                    r.failure("Lista de pacientes não é um array")
                elif not pacientes:
                    r.failure("Lista de pacientes vazia: seed não foi carregada")
                elif not all(isinstance(p, dict) and isinstance(p.get("id"), int)
                             and isinstance(p.get("name"), str) for p in pacientes):
                    r.failure("Estrutura de pacientes inválida")
                else:
                    r.success()
            except (ValueError, TypeError):
                r.failure("JSON inválido")

    @task(1)
    def verificar_saude(self):
        with self.client.get("/api/health", name="GET /api/health", catch_response=True, timeout=5) as r:
            if r.status_code != 200:
                r.failure(f"HTTP {r.status_code}")
                return
            try:
                if r.json().get("status") == "ok":
                    r.success()
                else:
                    r.failure("Status inesperado no health")
            except (ValueError, TypeError, AttributeError):
                r.failure("JSON inválido no health")


class PerfilMiniProntuario(LoadTestShape):
    """Uma sequência contínua: carga 20 -> estresse 50 -> recuperação 20."""
    def tick(self):
        segundos = self.get_run_time()
        if segundos < 60:
            return 20, 5
        if segundos < 120:
            return 50, 5
        if segundos < 180:
            return 20, 10
        return None


@events.quitting.add_listener
def resumo_sla(environment, **kwargs):
    stats = environment.stats.total
    if not stats.num_requests:
        environment.process_exit_code = 2
        print("[AVISO] Sem requisições; resultado inconclusivo")
        return
    # Percentis agregados não são suficientes para avaliar isoladamente
    # as três fases. Analisar *_stats_history.csv por janela temporal.
    print(f"[GLOBAL] reqs={stats.num_requests} p95={stats.get_response_time_percentile(.95):.0f}ms falhas={stats.fail_ratio:.2%}")
    print("[METAS NOMINAIS] p95 <= 400ms; falhas <= 1% em 20 usuários.")
    print("[LIMITAÇÃO] Verificar a fase de carga e os 30 segundos após a redução")
    print("da carga no histórico; o p95 global mistura as três fases.")
