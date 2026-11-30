"""Desafio B: catálogo de minicursos (70% lista; 30% detalhe)."""
from locust import HttpUser, between, task

class Visitante(HttpUser):
    wait_time = between(0.2, 0.6)

    @task(7)
    def listar_cursos(self):
        with self.client.get('/api/cursos', name='GET /api/cursos',
                             catch_response=True, timeout=5) as r:
            if r.status_code != 200:
                r.failure(f'HTTP {r.status_code}'); return
            try:
                d = r.json()
                itens = d['itens']
                if (d['total'] != 3 or not isinstance(itens, list) or
                    len(itens) != 3 or not any(x.get('nome') == 'Python' for x in itens)):
                    r.failure('Lista de cursos inesperada')
                else:
                    r.success()
            except (ValueError, KeyError, TypeError, AttributeError):
                r.failure('JSON inválido na lista')

    @task(3)
    def ver_python(self):
        with self.client.get('/api/cursos/1', name='GET /api/cursos/1',
                             catch_response=True, timeout=5) as r:
            if r.status_code != 200:
                r.failure(f'HTTP {r.status_code}'); return
            try:
                d = r.json()
                if d.get('id') != 1 or d.get('nome') != 'Python' or d.get('vagas') != 2:
                    r.failure('Detalhes do curso diferentes da regra')
                else:
                    r.success()
            except (ValueError, TypeError, AttributeError):
                r.failure('JSON inválido no detalhe')
