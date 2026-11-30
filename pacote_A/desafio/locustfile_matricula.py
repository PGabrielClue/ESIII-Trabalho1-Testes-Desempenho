"""Trabalho 1 / Pacote A: desempenho da matrícula acadêmica.

Execute somente contra o sistema didático local e com dados zerados.
200 matrículas válidas disponíveis: acima de 200 usuários virtuais, os extras
apenas consultam ofertas, sem compartilhar matrícula de aluno.
"""
import itertools
import os
import random
from locust import HttpUser, LoadTestShape, between, events, task

SLA_GERAL_MS = 800
SLA_COMPROVANTE_MS = 1500
LIMITE_ERRO_TECNICO = 0.01
aluno_sequence = itertools.count(1)
ALUNOS_POSSIVEIS = 200
COMBINACOES_SEM_CHOQUE = [
    ['ES3', 'BD2'], ['PW2', 'IHC'], ['RED', 'EMP'],
    ['BD2', 'MOB'], ['ES3', 'IHC', 'EMP'], ['BD2', 'PW2', 'IHC'],
]
regras_de_negocio = {'409': 0, '422': 0}
vagas_negativas_detectadas = 0


class Aluno(HttpUser):
    wait_time = between(1, 4)

    def on_start(self):
        numero = next(aluno_sequence)
        self.matricula = f'2026{numero:04d}' if numero <= ALUNOS_POSSIVEIS else None
        self.id_matricula = None
        self.tentou_matricular = False
        self.disciplinas = random.choice(COMBINACOES_SEM_CHOQUE)

    @task(5)
    def consultar_oferta(self):
        global vagas_negativas_detectadas
        with self.client.get('/api/disciplinas', name='GET /api/disciplinas',
                             catch_response=True, timeout=10) as r:
            if r.status_code != 200:
                r.failure(f'HTTP {r.status_code}'); return
            try:
                disciplinas = r.json()
                if not isinstance(disciplinas, list) or not disciplinas:
                    r.failure('Oferta vazia ou inválida'); return
                for d in disciplinas:
                    if not all(k in d for k in ('codigo', 'horario', 'vagas')):
                        r.failure('Disciplina incompleta'); return
                    if not isinstance(d['vagas'], int) or d['vagas'] < 0:
                        vagas_negativas_detectadas += 1
                        r.failure('Integridade: vagas negativas'); return
                r.success()
            except (ValueError, TypeError, KeyError):
                r.failure('JSON inválido na oferta')

    @task(3)
    def matricular(self):
        if self.matricula is None or self.tentou_matricular:
            return
        self.tentou_matricular = True
        corpo = {'aluno': self.matricula, 'disciplinas': self.disciplinas}
        with self.client.post('/api/matriculas', json=corpo,
                              name='POST /api/matriculas', catch_response=True,
                              timeout=10) as r:
            if r.status_code == 201:
                try:
                    d = r.json()
                    if not isinstance(d.get('id'), int) or d.get('aluno') != self.matricula:
                        r.failure('Resposta de matrícula inválida'); return
                    if d.get('disciplinas') != self.disciplinas:
                        r.failure('Disciplinas inesperadas'); return
                    self.id_matricula = d['id']
                    r.success()
                except (ValueError, TypeError, AttributeError):
                    r.failure('JSON de matrícula inválido')
            elif r.status_code in (409, 422):
                try:
                    dados = r.json()
                    if not isinstance(dados.get('erro'), str) or not dados['erro']:
                        r.failure('Rejeição sem explicação'); return
                except (ValueError, TypeError, AttributeError):
                    r.failure('Rejeição com JSON inválido'); return
                regras_de_negocio[str(r.status_code)] += 1
                r.success()
            else:
                r.failure(f'Falha técnica ou status inesperado HTTP {r.status_code}')

    @task(2)
    def comprovante(self):
        if self.id_matricula is None:
            return
        with self.client.get(f'/api/matriculas/{self.id_matricula}/comprovante',
                             name='GET /api/matriculas/[id]/comprovante',
                             catch_response=True, timeout=10) as r:
            if r.status_code != 200:
                r.failure(f'HTTP {r.status_code}'); return
            try:
                d = r.json()
                if (d.get('id') != self.id_matricula or
                    d.get('aluno') != self.matricula or
                    not str(d.get('comprovante', '')).startswith('COMP-')):
                    r.failure('Comprovante inconsistente'); return
                r.success()
            except (ValueError, TypeError, AttributeError):
                r.failure('JSON do comprovante inválido')


class Perfil(LoadTestShape):
    tipo = os.getenv('TIPO_TESTE', 'carga').lower()

    def tick(self):
        t = self.get_run_time()
        if self.tipo == 'carga':
            return (100, 20) if t < 120 else None
        if self.tipo == 'pico':
            return (200, 20) if t < 40 else None
        if self.tipo == 'estresse':
            faixa = int(t // 30) + 1
            return (min(400, faixa * 100), 20) if faixa <= 4 else None
        raise ValueError('TIPO_TESTE deve ser carga, pico ou estresse')


@events.quitting.add_listener
def verificar_sla(environment, **_):
    total = environment.stats.total
    if not total.num_requests:
        print('[SLA] INCONCLUSIVO: sem requisições')
        environment.process_exit_code = 2
        return
    geral = total.get_response_time_percentile(0.95)
    falhas = total.fail_ratio
    item = environment.stats.entries.get(('GET /api/matriculas/[id]/comprovante', 'GET'))
    comprovante = item.get_response_time_percentile(0.95) if item and item.num_requests else None
    passou = geral <= SLA_GERAL_MS and falhas < LIMITE_ERRO_TECNICO
    if comprovante is not None:
        passou = passou and comprovante <= SLA_COMPROVANTE_MS
    else:
        passou = False
    passou = passou and vagas_negativas_detectadas == 0
    print(f'[SLA] p95 geral {geral:.0f}ms (<=800), falhas {falhas:.2%} (<1%)')
    print(f'[SLA] p95 comprovante {comprovante}ms (<=1500)')
    print(f'[REGRAS] 409={regras_de_negocio["409"]}, 422={regras_de_negocio["422"]}')
    print(f'[INTEGRIDADE] vagas negativas encontradas: {vagas_negativas_detectadas}')
    print('[SLA] ATENDE' if passou else '[SLA] NAO ATENDE / INCONCLUSIVO')
    if not passou:
        environment.process_exit_code = 1
