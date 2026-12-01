#!/usr/bin/env python3
"""Gera relatorio.pdf diretamente dos resultados oficiais versionados no GitHub."""
import csv
import statistics
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
DATA = list(csv.DictReader((ROOT / "relatorios/registro_resultados.csv").open(encoding="utf-8-sig")))
BY = {row["cenario"]: row for row in DATA}
assert all(k in BY for k in ("A_carga_r1","B_carga20_r3","EX_A_estresse_r1","PRONTUARIO_continuo_r3")), "Faltam resultados oficiais"

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
pdfmetrics.registerFont(TTFont("DVS", FONT))
pdfmetrics.registerFont(TTFont("DVS-B", BOLD))
pdfmetrics.registerFontFamily("DVS", normal="DVS", bold="DVS-B")
ink=HexColor("#20394B")
navy=HexColor("#14354B")
teal=HexColor("#087F88")
muted=HexColor("#627481")
S={
  "title": ParagraphStyle("title",fontName="DVS-B",fontSize=21,leading=28,textColor=navy,spaceAfter=17),
  "h": ParagraphStyle("h",fontName="DVS-B",fontSize=14.4,leading=20,textColor=navy,spaceBefore=8,spaceAfter=13),
  "h2": ParagraphStyle("h2",fontName="DVS-B",fontSize=10.2,leading=15,textColor=teal,spaceBefore=13,spaceAfter=7),
  "body": ParagraphStyle("body",fontName="DVS",fontSize=8.35,leading=13,textColor=ink,spaceAfter=10),
  "small": ParagraphStyle("small",fontName="DVS",fontSize=7.2,leading=10.6,textColor=muted,spaceAfter=6),
  "head": ParagraphStyle("head",fontName="DVS-B",fontSize=7,leading=10,textColor=white),
  "cell": ParagraphStyle("cell",fontName="DVS",fontSize=7.0,leading=11,textColor=ink),
}
def P(s,which="body"):return Paragraph(s,S[which])
def H(s):return P(s,"h")
def H2(s):return P(s,"h2")
def item(s):return P("• "+s)
def page(s):return [PageBreak(),H(s)]
def celltable(head,rows,width):
    r=[[P(x,"head") for x in head]]+[[P(str(x),"cell") for x in row] for row in rows]
    t=Table(r,colWidths=width,repeatRows=1)
    t.setStyle(TableStyle([
      ("BACKGROUND",(0,0),(-1,0),navy),
      ("ROWBACKGROUNDS",(0,1),(-1,-1),[white,HexColor("#F2F8F9")]),
      ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
      ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8),
      ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
    ]))
    return t
def f(v,prec=0):return f"{float(v):.{prec}f}".replace(".",",")
def row(name):return BY[name]
def avg(prefix,field):
    return statistics.mean(float(row(prefix+f"_r{i}")[field]) for i in (1,2,3))
def chart(path,names,values,ylabel,threshold=None):
    fig,ax=plt.subplots(figsize=(7.8,2.45))
    bars=ax.bar(names,values,color=["#188B8B"]*(len(names)-1)+["#C84E55"])
    if threshold is not None:
        ax.axhline(threshold,color="#D38A31",linestyle="--",linewidth=1.6,label="Referência")
        ax.legend(loc="upper left",frameon=False,fontsize=7)
    ax.set_ylabel(ylabel,fontsize=8)
    ax.grid(axis="y",alpha=.15)
    ax.set_axisbelow(True)
    for sp in ax.spines.values():sp.set_visible(False)
    for b,v in zip(bars,values):
        ax.text(b.get_x()+b.get_width()/2,v+max(values)*.025,f(v,1),ha="center",fontsize=7)
    ax.set_ylim(0,max(values)*1.18)
    fig.tight_layout(pad=1.1)
    fig.savefig(path,dpi=130,bbox_inches="tight")
    plt.close(fig)
def figimage(path):
    from PIL import Image as PIL
    with PIL.open(path) as im: w,h=im.size
    width=480
    return Image(str(path),width=width,height=min(155,width*h/w))
def decorate(c,doc):
    w,h=A4
    c.setStrokeColor(HexColor("#D8E5E7"))
    c.line(45,h-42,w-45,h-42)
    c.setFont("DVS-B",7.5)
    c.setFillColor(teal)
    c.drawString(45,h-33,"IFPI  •  ENGENHARIA DE SOFTWARE III")
    c.setFont("DVS",7)
    c.setFillColor(muted)
    c.drawRightString(w-45,h-33,"TRABALHO 1 / DESEMPENHO")
    c.line(45,42,w-45,42)
    c.drawString(45,29,"Paulo Gabriel  |  Isaac Borges  |  01/12/2026")
    c.drawRightString(w-45,29,f"Página {doc.page}")

with tempfile.TemporaryDirectory() as td:
    td=Path(td)
    a=td/"a.png";b=td/"b.png";c=td/"c.png"
    chart(a,["Carga","Pico","Estresse"],[avg("A_carga","p95_ms"),avg("A_pico","p95_ms"),avg("A_estresse","p95_ms")],"p95 médio (ms)",800)
    chart(b,["1","5","20","50","100","20 rec."],[avg("B_inicial","falhas_pct"),avg("B_ref5","falhas_pct"),avg("B_carga20","falhas_pct"),avg("B_estresse50","falhas_pct"),avg("B_estresse100","falhas_pct"),avg("B_recuperacao20","falhas_pct")],"Falhas (%)",1)
    chart(c,["Ex. A carga","Ex. A estresse"],[160,13000],"p95 relatório vendas (ms)",2000)
    story=[
      Spacer(1,20),P("RELATÓRIO FINAL<br/>TESTES DE DESEMPENHO","title"),
      P("<b>Trabalho 1.</b> Pacote A (Sabor Express e Matrícula Acadêmica), Pacote B (Biblioteca e Minicursos) e projeto anterior Mini-Prontuário."),
      P("Equipe identificada: Paulo Gabriel e Isaac Borges. Resultados produzidos em 30/11 e 01/12/2026 com Locust; Python 3.11; GitHub Actions."),
      H2("Síntese: 33 execuções e 190.002 requisições"),
      item("<b>Desafio A:</b> nove execuções, todas acima do limite geral de 800 ms. O comprovante é o gargalo principal."),
      item("<b>Desafio B:</b> com 20 usuários, p95 = 33 ms e 0 falhas; com 100, cerca de 31% de respostas rejeitadas por saturação."),
      item("<b>Exemplos:</b> A passa na carga, falha no estresse por relatório de vendas; B apresentou p95 = 33 ms e 0 falhas."),
      item("<b>Projeto anterior:</b> três ciclos 20 → 50 → 20 usuários, p95 global = 2 ms, 0 falhas."),
      H2("Objetivo"),
      P("Avaliar se cada sistema atende metas mensuráveis de latência, vazão e falhas, identificar gargalos sob carga, estresse e pico e investigar a recuperação. Cada script verifica status HTTP e conteúdo das respostas."),
      P("Aprovação da execução automatizada no GitHub Actions não equivale a aprovação dos SLAs. Os resultados exploratórios sem Locust não foram somados.", "small"),
    ]
    story += page("1. Plano, critérios e ambiente")
    story += [
      celltable(["Objeto","Cenário e meta pré-definida"],[
         ["Desafio A","Carga: 100 usuários por 120 s. p95 geral ≤ 800 ms; comprovante ≤ 1.500 ms; falhas técnicas < 1%; sem vagas negativas."],
         ["Desafio B","20 usuários por 90 s. p95 ≤ 500 ms; falhas ≤ 1%; recuperar o patamar nominal até 30 s após estresse."],
         ["Mini-Prontuário","20 usuários por 60 s: p95 ≤ 400 ms e falhas ≤ 1%. Estresse de 50 usuários, depois retorno a 20."],
      ],[110,385]),
      H2("Escopo de execução"),
      item("Desafio A: carga 100, pico 200 e estresse progressivo até 400 usuários; três repetições por cenário."),
      item("Desafio B: 1, 5, 20, 50, 100 e 20 usuários na recuperação; três repetições por patamar."),
      item("Exemplo resolvido A: carga e estresse. Exemplo resolvido B: catálogo com 20 leitores. Cada exemplo foi executado uma vez."),
      item("Mini-Prontuário: três ciclos contínuos de 180 segundos com fases 20 → 50 → 20 usuários."),
      H2("Ambiente"),
      P("Runner GitHub Actions Ubuntu/Linux x64; 2 CPUs virtuais e ~7,7 GiB de RAM registrados na execução complementar. Python 3.11.18 e Locust 2.47.0; Node.js 20.20.2, Express/TypeScript e SQLite no projeto anterior. Servidor e gerador de carga compartilharam o runner. O hardware exato da execução inicial não foi registrado."),
      H2("Interpretação dos indicadores"),
      P("<b>p95:</b> 95% das requisições respondidas até o valor indicado. <b>Vazão:</b> requisições por segundo. <b>Falhas:</b> proporção de requisições incorretas, com erro ou tempo limite. Verificações de regras de negócio 409/422 válidas no Pacote A não são falhas técnicas."),
    ]
    story += page("2. Desafio A — matrícula acadêmica")
    story += [
      P("O roteiro exercita consulta de disciplinas, matrícula com identidade própria e emissão de comprovante. As métricas de cada cenário foram medidas três vezes."),
      celltable(["Perfil","p95 em r1 / r2 / r3 (ms)","Falhas em r1 / r2 / r3"],[
         ["Carga (100)","3.300 / 6.200 / 7.500","0 / 1 / 2"],
         ["Pico (200)","3.100 / 3.600 / 3.500","0 / 0 / 0"],
         ["Estresse (até 400)","6.600 / 10.000 / 4.700","48 / 308 / 143"],
      ],[125,190,180]),
      Spacer(1,13),figimage(a),P("Figura 1 — p95 médio por cenário comparado com meta geral de 800 ms.","small"),
      H2("Achados"),
      item("Nenhum cenário atingiu o p95 geral. No estresse, as repetições 2 e 3 também violaram o limite de 1% de falhas."),
      item("Na carga r1, o comprovante apresentou p95 de 4.100 ms, enquanto oferta e matrícula ficaram em 23 e 62 ms. O comprovante chegou a p95 de 10.000 ms no estresse."),
      item("Os logs não apontaram vagas negativas. Alguns timeouts de comprovante surgiram como HTTP 0 no teste: rótulo de falha de transporte, não status HTTP do servidor."),
      P("<b>Limitação:</b> acima de 200 usuários virtuais, o código atribui somente consulta aos excedentes; 400 usuários não significam 400 matrículas simultâneas.", "small"),
    ]
    story += page("3. Desafio B — consultas de minicursos")
    story += [
      P("O cenário divide tarefas em 70% listagem de cursos e 30% detalhes de Python, verificando status HTTP 200 e campos esperados."),
      celltable(["Patamar","p95 médio","Taxa média de falhas","Vazão média"],[
         ["1 usuário","33 ms","0%","2,3 req/s"],
         ["5 usuários","32 ms","0%","11,4 req/s"],
         ["20 usuários","33 ms","0%","43,9 req/s"],
         ["50 usuários","68 ms","~0,0035%","107,7 req/s"],
         ["100 usuários","130 ms","31,25%","186,1 req/s"],
         ["20 / recuperação","33 ms","0%","43,9 req/s"],
      ],[118,108,140,129]),
      Spacer(1,12),figimage(b),P("Figura 2 — taxa média de falhas por patamar; linha tracejada indica 1%.","small"),
      H2("Achados"),
      item("Com 20 usuários, as três repetições cumpriram p95 ≤ 500 ms e falhas ≤ 1%."),
      item("Com 100 usuários, falharam 5.159, 5.199 e 5.182 requisições, ou 31,15%, 31,34% e 31,25%. O servidor didático limita quatro consultas simultâneas e retorna HTTP 503."),
      item("Após o estresse, nova execução com 20 usuários teve p95 de 33 ms e zero falhas. Como foi um teste separado, com reset e intervalo, o prazo de 30 s não foi comprovado rigorosamente."),
      P("O p95 rápido das respostas que chegam não compensa a alta taxa de rejeição no estresse.", "small"),
    ]
    story += page("4. Exemplos resolvidos A e B")
    story += [
      P("As medições abaixo foram executadas novamente, com os scripts do material da disciplina; não são resultados fornecidos previamente pelo professor."),
      celltable(["Cenário","Requisições","p95 geral","Falhas"],[
         ["A / carga (50 usuários)","2.768","71 ms","0%"],
         ["A / estresse (até 250 usuários)","18.911","33 ms","0%"],
         ["B / catálogo (20 leitores)","3.929","33 ms","0%"],
      ],[225,95,90,85]),
      H2("O gargalo oculto no exemplo A"),figimage(c),
      P("Figura 3 — p95 específico de GET /api/relatorio/vendas; limite: 2.000 ms.","small"),
      item("Na carga A, a rota de vendas registrou p95 de 160 ms, atendendo ao SLA."),
      item("No estresse A, apesar do p95 geral de 33 ms, o p95 do relatório foi 13.000 ms e o próprio script concluiu REPROVADO."),
      item("O exemplo B teve p95 de 33 ms e nenhuma falha na consulta ao catálogo."),
      P("<b>Lição:</b> medir só o agregado pode esconder gargalos críticos em endpoints menos usados."),
    ]
    story += page("5. Projeto anterior — Mini-Prontuário")
    story += [
      P("Foi testada a aplicação de pacientes desenvolvida pela equipe em Programação para Internet II. O código original (TypeScript/Express e SQLite) foi obtido em commit fixo; dados fictícios e banco restaurado antes de cada repetição."),
      P("<b>Operações:</b> GET /api/patients (90%) e GET /api/health (10%), validando status, lista e conteúdo JSON."),
      celltable(["Ciclo contínuo","Requisições","p95 global","Falhas","Vazão"],[
        ["r1: 20→50→20","9.686","2 ms","0%","53,77 req/s"],
        ["r2: 20→50→20","9.717","2 ms","0%","53,94 req/s"],
        ["r3: 20→50→20","9.689","2 ms","0%","53,79 req/s"],
      ],[130,105,90,72,98]),
      H2("Etapas do experimento"),
      item("0 a 60 s: carga nominal com 20 usuários."),
      item("60 a 120 s: estresse com 50 usuários."),
      item("120 a 180 s: redução para 20 usuários e observação da estabilidade."),
      H2("Interpretação"),
      P("Não houve falhas e o p95 global foi 2 ms nas três repetições, sem saturação identificada até 50 usuários. Os históricos mostram o retorno à quantidade nominal de usuários sem aumento observado das falhas."),
      P("Os percentis do histórico são acumulados: apesar da estabilidade observada, eles não isolam rigorosamente uma janela de 30 segundos. Recomenda-se um acompanhamento temporal com percentil por janela para determinar o tempo exato de recuperação."),
      P("<b>Proveniência:</b> Isaac-borges/Atividades-programacao-para-internet-II, pasta projeto-base-camadas, commit ca4482609cf2a20442fcd4e3acf86a9bcf649a9b.", "small"),
    ]
    story += page("6. Limitações e conclusões")
    story += [
      H2("Limitações"),
      item("As medições descrevem os ambientes de teste e não podem ser extrapoladas diretamente para produção."),
      item("Servidor e carga executaram no mesmo runner; os recursos podem variar conforme a infraestrutura."),
      item("O Pacote B tem uma restrição didática de concorrência. O desafio A limita as identidades a 200 alunos."),
      item("A primeira automação não aplicou parada automática após falhas > 20% por dez segundos."),
      item("Em recuperação, observar p95 agregado não basta para provar o prazo de 30 segundos sem séries temporais por janela."),
      H2("Recomendações"),
      item("<b>Pacote A:</b> reduzir bloqueio e fila na geração de comprovantes; testar novamente após otimização."),
      item("<b>Pacote B:</b> aumentar/reconfigurar capacidade de consultas e avaliar fila ou estratégias de rejeição controlada."),
      item("<b>Exemplo A:</b> eliminar o bloqueio prolongado da geração do relatório de vendas sob estresse."),
      item("<b>Mini-Prontuário:</b> ampliar massa de dados e cenários de escrita; medir recursos de servidor separados do gerador."),
      H2("Conclusão"),
      P("Os testes conseguiram medir o comportamento dos dois pacotes e de um sistema anterior da equipe. As metas de latência do desafio A não foram cumpridas. No desafio B, a carga prevista foi aprovada, mas houve muitas rejeições com 100 usuários. O exemplo A revelou um gargalo específico no relatório de vendas. O Mini-Prontuário não apresentou falhas nos três ciclos estudados. O trabalho apresenta hipóteses, evidências reproduzíveis e recomendações."),
      H2("Rastreabilidade e reprodução"),
      P("Repositório: PGabrielClue/ESIII-Trabalho1-Testes-Desempenho. Evidências originais: resultados/ e resultados_complementares/. Tabela: relatorios/registro_resultados.csv. Planos e análise: relatorios/plano_e_relatorio.md e relatorios/complementos_locust.md. GitHub Actions: execuções 46338036448 (desafios) e 46769274070 (exemplos e projeto anterior)."),
      P("Documentação emitida em 01/12/2026. Não contabiliza os testes exploratórios preliminares sem Locust.", "small"),
    ]
    output=ROOT/"relatorio.pdf"
    doc=SimpleDocTemplate(str(output),pagesize=A4,leftMargin=50,rightMargin=50,topMargin=54,bottomMargin=54,title="Trabalho 1 - Relatório de desempenho")
    doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
    npages=len(PdfReader(str(output)).pages)
    if not 4<=npages<=8:
        raise SystemExit(f"Relatório precisa de 4 a 8 páginas: saiu com {npages}")
    print(f"PDF gerado: {output}, {npages} páginas")
