#!/usr/bin/env python3
"""Gera entrega/atividade-final.pdf (respostas, evidencias, reflexao e extras) a partir de
respostas/atividade-final.md e evidencias/atividade/*.txt. Usa Cairo + Pango."""
import html, pathlib, re
import cairo, gi
gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo

RAIZ = pathlib.Path(__file__).resolve().parent.parent
W, H, M = 595, 842, 48
surf = cairo.PDFSurface(str(RAIZ / "entrega/atividade-final.pdf"), W, H)
cr = cairo.Context(surf)
y, pagina = M, 1

def layout(markup, fonte, largura):
    l = PangoCairo.create_layout(cr)
    PangoCairo.context_set_resolution(l.get_context(), 72)
    l.context_changed()
    l.set_font_description(Pango.FontDescription(fonte))
    l.set_width(int(largura * Pango.SCALE))
    l.set_wrap(Pango.WrapMode.WORD_CHAR)
    l.set_markup(markup, -1)
    return l

def rodape():
    l = layout(str(pagina), "DejaVu Sans 8", W - 2 * M)
    l.set_alignment(Pango.Alignment.CENTER)
    cr.set_source_rgb(.4, .4, .4); cr.move_to(M, H - 30); PangoCairo.show_layout(cr, l)

def nova_pagina():
    global y, pagina
    rodape(); cr.show_page(); pagina += 1; y = M

def cabe(altura):
    if y + altura > H - M:
        nova_pagina()

def texto(markup, fonte="DejaVu Sans 10", depois=5, recuo=0, junto=0):
    global y
    l = layout(markup, fonte, W - 2 * M - recuo)
    alt = l.get_pixel_size()[1]
    cabe(alt + junto)
    cr.set_source_rgb(.08, .08, .08); cr.move_to(M + recuo, y); PangoCairo.show_layout(cr, l)
    y += alt + depois

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r'<span font_family="DejaVu Sans Mono" size="90%">\1</span>', s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

def terminal(linhas):
    """Bloco escuro de terminal; quebra entre paginas quando preciso."""
    global y
    for linha in linhas:
        m = re.match(r"^(\S+@\S+?):(\S+?)\$ (.*)$", linha)
        if m:
            mk = (f'<span foreground="#5fd787"><b>{html.escape(m[1])}</b></span>:'
                  f'<span foreground="#6cb6ff">{html.escape(m[2])}</span>$ {html.escape(m[3], quote=False)}')
        else:
            mk = html.escape(linha.expandtabs(), quote=False) or " "
        l = layout(mk, "DejaVu Sans Mono 6.6", W - 2 * M - 12)
        alt = l.get_pixel_size()[1]
        cabe(alt)
        cr.set_source_rgb(.12, .12, .12); cr.rectangle(M, y, W - 2 * M, alt + .6); cr.fill()
        cr.set_source_rgb(.93, .93, .92); cr.move_to(M + 6, y); PangoCairo.show_layout(cr, l)
        y += alt
    y += 10

def blocos(nome):
    """Divide uma evidencia em [(comando, [linhas])]."""
    saida = []
    for linha in (RAIZ / f"evidencias/atividade/{nome}.txt").read_text().rstrip().split("\n"):
        m = re.match(r"^\S+@\S+?:\S+?\$ (.*)$", linha)
        if m:
            saida.append((m[1], [linha]))
        elif saida and not re.match(r"^(Waiting for|Warning:|All commands and output|If you don't see)", linha):
            saida[-1][1].append(linha)
    return saida

def evidencia(titulo, nome, *filtros):
    """Mostra os comandos de uma evidencia que comecam com algum dos filtros (todos, se vazio)."""
    escolhidos = [b for c, b in blocos(nome) if not filtros or c.startswith(filtros)]
    assert escolhidos, (nome, filtros)
    texto(f"<i>{html.escape(titulo)}</i>", "DejaVu Sans 9", 4, junto=60)
    terminal([l for b in escolhidos for l in b])

def evidencias(etapa):
    texto("<b>Evidências</b>", "DejaVu Sans 11", 5, junto=90)
    if etapa == 0:
        evidencia("Namespaces, com o namespace atividade", "00-preparacao", "kubectl get namespaces")
    elif etapa == 1:
        evidencia("pod-yaml.yaml preenchido e get pods depois de apagar o pod-yaml", "01-pods-yaml",
                  "cat pod-yaml", "kubectl apply", "kubectl get pods", "kubectl delete pod pod-yaml")
    elif etapa == 2:
        evidencia("Rolling update, deploy com erro, rollback, histórico e imagem final", "02b-rolling-update-rollback",
                  "kubectl set image", "kubectl get pods", "kubectl rollout undo", "kubectl rollout history",
                  "kubectl get deployment site")
    elif etapa == 3:
        evidencia("Services, Ingress e curl com cabeçalho Host", "03c-ingress-host",
                  "kubectl get svc", "kubectl get ingress", "curl -s -H", "curl -H")
    elif etapa == 4:
        evidencia(r"StatefulSet, Pods, PVC e \dt", "04-postgres", "kubectl get statefulset", "kubectl exec")
    elif etapa == 5:
        evidencia("Os quatro curl do passo 5.4", "05b-testes", "H=", "curl")
        evidencia("get all,pvc,ingress", "05b-testes", "kubectl get all")
    elif etapa == 6:
        evidencia("6D: troca da versão 1.0 para a 2.0", "06D-rolling-2.0",
                  "( while", "kubectl set image", "grep", "head")
        evidencia("6D: versão quebrada, rollback e rollout history", "06D-quebrada-rollback")
        evidencia("6E: respostas antes e depois do rollout restart", "06E-configmap")

md = (RAIZ / "respostas/atividade-final.md").read_text()
secoes = re.split(r"^## ", md, flags=re.M)[1:]

texto("<b>Atividade Final: Kubernetes com K3s</b>", "DejaVu Sans 18", 8)
texto("Aluno: Cassiano Soares", depois=4)
texto("Ambiente: K3s v1.37.3+k3s1 local, em Linux Mint 22.3 (no lugar da EC2 da AWS).", depois=4)
texto("As evidências são saídas reais dos comandos; mensagens de espera e avisos foram omitidos.", depois=14)

def corpo(bruto):
    paragrafo, codigo = [], []
    def fecha():
        if paragrafo:
            s = " ".join(paragrafo)
            texto(inline(s), recuo=10 if re.match(r"^(\d+\.|-) ", s) else 0)
            paragrafo.clear()
        if codigo:
            terminal(codigo); codigo.clear()
    for linha in bruto.split("\n"):
        if linha.startswith("       "):
            if paragrafo: fecha()
            codigo.append(linha[7:])
        elif not linha.strip():
            fecha()
        else:
            if codigo or re.match(r"^\s*(\d+\.|-) |^\*\*", linha):
                fecha()
            paragrafo.append(linha.strip())
    fecha()

for secao in secoes:
    titulo, bruto = secao.split("\n", 1)
    if titulo.startswith("Limpeza"):
        continue
    n = re.match(r"Etapa (\d)", titulo)
    nome = {"Etapa 7": "Etapa 7: reflexão final"}.get(titulo, titulo)
    texto(f"<b>{html.escape(nome)}</b>", "DejaVu Sans 14", 7, junto=80)
    if n and int(n[1]) < 7:
        texto("<b>Respostas</b>", "DejaVu Sans 11", 5, junto=40)
    if titulo == "Etapa 1":
        texto(inline("Anotações do passo 1.2: Pod `pod-aluno` com IP `10.42.0.144`, no nó `cranio-mcr-a520m-dxv3`. "
                     "Eventos: `Scheduled`, `Pulling`, `Pulled`, `Created` e `Started`."))
    corpo(bruto)
    if n and int(n[1]) < 7:
        y += 4
        evidencias(int(n[1]))
    if titulo.startswith("Desafios extras"):
        texto("<b>Evidências dos desafios extras</b>", "DejaVu Sans 11", 5, junto=90)
        evidencia("Extras 1 e 2: ReplicaSet apagado; edit seguido de apply", "bonus-1-2")
        evidencia("Extra 3: limite de 256Mi", "bonus-3-memoria", "kubectl set resources deployment/tarefas --limits=memory=256Mi",
                  "sleep", "kubectl get pods", "kubectl describe")
        evidencia("Extra 4: troca da senha", "bonus-4-senha")
rodape()
surf.finish()
print("paginas:", pagina)
