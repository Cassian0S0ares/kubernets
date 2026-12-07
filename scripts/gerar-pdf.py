#!/usr/bin/env python3
"""Gera entrega/atividade-final.pdf a partir de respostas/, evidencias/ e atividade/.
Tambem atualiza prints/atividade/*.png em alta resolucao. Usa Cairo + Pango + render.py."""
import html, pathlib, re, subprocess, tempfile
import cairo, gi
gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ALUNO, RA = "Cassiano Luiz Brandes Soares", "2105977"
W, H, M = 595, 842, 44
LARG = W - 2 * M
AZUL, ESCURO, CINZA, CLARO = (.196, .424, .898), (.07, .13, .27), (.42, .45, .52), (.945, .957, .984)

# ---------------------------------------------------------------- prints
def gerar_prints():
    altura_linha = {}
    for txt in sorted((RAIZ / "evidencias/atividade").glob("*.txt")):
        colorido = re.sub(r"(?m)^(\S+@\S+?):(\S+?)\$ ", "\033[1;32m\\1\033[0m:\033[1;34m\\2\033[0m$ ", txt.read_text())
        with tempfile.NamedTemporaryFile("w", suffix=".log") as f:
            f.write(colorido); f.flush()
            r = subprocess.run(["python3", str(RAIZ / "scripts/render.py"), f.name,
                                str(RAIZ / f"prints/atividade/{txt.stem}.png")], capture_output=True, text=True, check=True)
        altura_linha[txt.stem] = int(r.stdout.split()[-1])
    return altura_linha

ALTURAS = gerar_prints()

# ---------------------------------------------------------------- desenho
class Doc:
    def __init__(self, destino, paginas_sumario):
        self.surf = cairo.PDFSurface(destino, W, H)
        self.cr = cairo.Context(self.surf)
        self.y, self.pagina, self.figura = M, 1, 0
        self.marcas, self.sumario = [], paginas_sumario

    def layout(self, markup, fonte, largura=LARG, alinhar=None):
        l = PangoCairo.create_layout(self.cr)
        PangoCairo.context_set_resolution(l.get_context(), 72)
        l.context_changed()
        l.set_font_description(Pango.FontDescription(fonte))
        l.set_width(int(largura * Pango.SCALE))
        l.set_wrap(Pango.WrapMode.WORD_CHAR)
        if alinhar: l.set_alignment(alinhar)
        l.set_markup(markup, -1)
        return l

    def escreve(self, markup, fonte, x, y, largura=LARG, cor=ESCURO, alinhar=None):
        l = self.layout(markup, fonte, largura, alinhar)
        self.cr.set_source_rgb(*cor); self.cr.move_to(x, y); PangoCairo.show_layout(self.cr, l)
        return l.get_pixel_size()[1]

    def caixa(self, x, y, w, h, cor, r=5):
        c = self.cr
        c.new_sub_path()
        for cx, cy, a in ((x + w - r, y + r, -1), (x + w - r, y + h - r, 0), (x + r, y + h - r, 1), (x + r, y + r, 2)):
            c.arc(cx, cy, r, a * 1.5708, (a + 1) * 1.5708)
        c.close_path(); c.set_source_rgb(*cor); c.fill()

    def moldura(self):
        if self.pagina == 1:
            return
        self.escreve("Atividade Final · Kubernetes com K3s", "Sans 7.5", M, 20, cor=CINZA)
        self.escreve(f"{ALUNO} · RA {RA}", "Sans 7.5", M, 20, cor=CINZA, alinhar=Pango.Alignment.RIGHT)
        self.cr.set_source_rgb(*AZUL); self.cr.rectangle(M, 33, LARG, .8); self.cr.fill()
        self.escreve(str(self.pagina), "Sans 8", M, H - 28, cor=CINZA, alinhar=Pango.Alignment.CENTER)

    def nova(self):
        self.moldura(); self.cr.show_page(); self.pagina += 1; self.y = M + 6

    def cabe(self, alt):
        if self.y + alt > H - M:
            self.nova()

    def texto(self, markup, fonte="Sans 9.6", depois=6, recuo=0, cor=ESCURO, junto=0):
        alt = self.layout(markup, fonte, LARG - recuo).get_pixel_size()[1]
        self.cabe(alt + junto)
        self.escreve(markup, fonte, M + recuo, self.y, LARG - recuo, cor)
        self.y += alt + depois

    def secao(self, rotulo, titulo, extra="", pagina_nova=True):
        if pagina_nova and self.y > M + 7:
            self.nova()
        self.cabe(110)
        self.marcas.append((rotulo, titulo, self.pagina))
        self.cr.set_source_rgb(*AZUL)
        self.caixa(M, self.y, LARG, 46, AZUL, 7)
        self.escreve(html.escape(rotulo.upper()), "Sans Bold 8", M + 14, self.y + 7, cor=(.82, .88, 1))
        self.escreve(html.escape(titulo), "Sans Bold 14", M + 14, self.y + 20, cor=(1, 1, 1))
        if extra:
            self.escreve(html.escape(extra), "Sans 8.5", M, self.y + 8, LARG - 14, (.9, .93, 1), Pango.Alignment.RIGHT)
        self.y += 58

    def subtitulo(self, t, junto=80):
        self.cabe(24 + junto)
        self.cr.set_source_rgb(*AZUL); self.cr.rectangle(M, self.y + 2, 3, 13); self.cr.fill()
        self.escreve(f"<b>{html.escape(t)}</b>", "Sans 11.5", M + 10, self.y)
        self.y += 24

    def pergunta(self, n, pergunta, resposta):
        p = self.layout(f"<b>{pergunta}</b>", "Sans 9.2", LARG - 40).get_pixel_size()[1]
        r = self.layout(resposta, "Sans 9.4", LARG - 40).get_pixel_size()[1]
        alt = p + r + 17
        self.cabe(alt)
        self.caixa(M, self.y, LARG, alt, CLARO)
        self.caixa(M + 8, self.y + 7, 17, 17, AZUL, 8.5)
        self.escreve(f"<b>{n}</b>", "Sans 8.5", M + 8, self.y + 10, 17, (1, 1, 1), Pango.Alignment.CENTER)
        self.escreve(f"<b>{pergunta}</b>", "Sans 9.2", M + 32, self.y + 7, LARG - 40)
        self.escreve(resposta, "Sans 9.4", M + 32, self.y + p + 11, LARG - 40, (.16, .17, .2))
        self.y += alt + 6

    def imagem(self, nome, legenda):
        """Print com barra de janela; se nao couber, continua na pagina seguinte sem cortar linhas."""
        img = cairo.ImageSurface.create_from_png(str(RAIZ / f"prints/atividade/{nome}.png"))
        iw, ih, lin = img.get_width(), img.get_height(), ALTURAS[nome]
        linhas = (ih - 4) // lin - 1          # a ultima linha do terminal fica vazia
        util = min(ih, linhas * lin + 8)
        esc = min(LARG / iw, .5)
        passo = lin * esc
        self.figura += 1
        feito, parte = 0, 0
        while feito < util:
            livre = H - M - self.y - 36
            if livre < min(8 * passo, (util - feito) * esc):
                self.nova(); continue
            resto = util - feito
            fatia = resto if resto * esc <= livre else int(livre / passo) * lin
            cont = " (continuação)" if parte else ""
            self.escreve(f"<b>Print {self.figura}</b> · {html.escape(legenda)}{cont}", "Sans 8.3", M, self.y, cor=CINZA)
            self.y += 14
            self.caixa(M, self.y, LARG, 13 + fatia * esc + 4, (.118, .118, .118), 5)
            for i, cor in enumerate(((1, .37, .34), (1, .74, .18), (.16, .79, .25))):
                self.cr.set_source_rgb(*cor); self.cr.arc(M + 10 + i * 10, self.y + 7, 2.8, 0, 6.29); self.cr.fill()
            self.y += 13
            c = self.cr
            c.save(); c.translate(M + (LARG - iw * esc) / 2, self.y); c.scale(esc, esc)
            c.rectangle(0, 0, iw, fatia); c.clip()
            c.set_source_surface(img, 0, -feito); c.paint(); c.restore()
            self.y += fatia * esc + 15
            feito += fatia; parte += 1

    def codigo(self, arquivo):
        linhas = (RAIZ / "atividade" / arquivo).read_text().rstrip().split("\n")
        self.cabe(80)
        def cab(cont=""):
            self.caixa(M, self.y, LARG, 18, ESCURO, 4)
            self.escreve(f"<b>{arquivo}</b>{cont}", "Monospace 8.5", M + 9, self.y + 4, cor=(1, 1, 1))
            self.y += 20
        cab()
        for n, linha in enumerate(linhas, 1):
            if self.y + 10 > H - M:
                self.nova(); cab(" (continuação)")
            self.cr.set_source_rgb(*CLARO); self.cr.rectangle(M, self.y, LARG, 9.6); self.cr.fill()
            self.escreve(f"{n:>3}", "Monospace 7.2", M + 4, self.y, 24, CINZA)
            m = re.match(r"^(\s*(?:- )?)([\w./-]+)(:)(.*)$", linha)
            mk = (f'{m[1]}<span foreground="#1d4ed8"><b>{m[2]}</b></span>{m[3]}{html.escape(m[4], quote=False)}'
                  if m else html.escape(linha, quote=False))
            self.escreve(mk, "Monospace 7.2", M + 32, self.y, LARG - 36)
            self.y += 9.6
        self.y += 12

    def diagrama(self):
        passos = [("Cliente", 'curl -H "Host: tarefas.local" http://localhost/api/tarefas'),
                  ("Traefik", "Ingress Controller na porta 80 do nó"),
                  ("Ingress tarefas", "host tarefas.local, caminho /"),
                  ("Service tarefas", "ClusterIP, porta 80 → 8080"),
                  ("Pods do Deployment tarefas", "3 réplicas · ConfigMap tarefas-config · Secret db-secret"),
                  ("Service postgres", "headless, porta 5432"),
                  ("Pod postgres-0 (StatefulSet)", "senha vinda do Secret db-secret"),
                  ("PVC data-postgres-0", "volume de 2Gi onde os dados ficam")]
        self.cabe(len(passos) * 40)
        for i, (nome, det) in enumerate(passos):
            self.caixa(M + 70, self.y, LARG - 140, 29, CLARO, 6)
            self.cr.set_source_rgb(*AZUL); self.cr.rectangle(M + 70, self.y + 4, 3, 21); self.cr.fill()
            self.escreve(f"<b>{html.escape(nome)}</b>", "Sans 9", M + 70, self.y + 3, LARG - 140, alinhar=Pango.Alignment.CENTER)
            self.escreve(html.escape(det), "Sans 7.5", M + 70, self.y + 16, LARG - 140, CINZA, Pango.Alignment.CENTER)
            self.y += 29
            if i < len(passos) - 1:
                self.escreve("▼", "Sans 7", M, self.y + 1, cor=AZUL, alinhar=Pango.Alignment.CENTER)
                self.y += 11
        self.y += 12

    def capa(self):
        c = self.cr
        c.set_source_rgb(*ESCURO); c.rectangle(0, 0, W, 330); c.fill()
        c.set_source_rgb(*AZUL); c.rectangle(0, 330, W, 7); c.fill()
        self.escreve("CURSO DE KUBERNETES COM K3s", "Sans Bold 10", M, 105, cor=(.55, .7, 1))
        self.escreve("<b>Atividade Final</b>", "Sans 36", M, 130, cor=(1, 1, 1))
        self.escreve("Monte o seu ambiente no Kubernetes, do zero", "Sans 13", M, 190, cor=(.82, .86, .95))
        for i, (rot, val) in enumerate((("ALUNO", ALUNO), ("RA", RA), ("DATA", "07/12/2026"),
                ("AMBIENTE", "K3s v1.37.3+k3s1 em máquina local com Linux Mint 22.3 (no lugar da EC2 da AWS)"))):
            y = 385 + i * 52
            self.escreve(rot, "Sans Bold 7.5", M, y, cor=AZUL)
            self.escreve(html.escape(val), "Sans Bold 14" if i < 2 else "Sans 11", M, y + 13)
        self.caixa(M, 610, LARG, 140, CLARO, 8)
        self.escreve("<b>Conteúdo da entrega</b>", "Sans 11", M + 16, 622)
        for i, t in enumerate(("Respostas às perguntas de todas as etapas",
                               "Evidências pedidas em cada etapa (prints dos comandos)",
                               "Arquivos YAML finais da pasta atividade (9 arquivos)",
                               "Reflexão final (etapa 7) e os 4 desafios extras")):
            self.escreve(f'<span foreground="#326ce5"><b>{i + 1}</b></span>   {t}', "Sans 9.8", M + 16, 648 + i * 23)

    def indice(self):
        self.escreve("<b>Sumário</b>", "Sans 20", M, self.y); self.y += 44
        for rotulo, titulo, pag in self.sumario:
            self.escreve(f"<b>{html.escape(rotulo)}</b>", "Sans 9.5", M, self.y, 100, AZUL)
            self.escreve(html.escape(titulo), "Sans 10", M + 100, self.y)
            self.escreve(str(pag), "Sans 10", M, self.y, cor=CINZA, alinhar=Pango.Alignment.RIGHT)
            self.cr.set_source_rgb(.87, .89, .93); self.cr.rectangle(M, self.y + 19, LARG, .6); self.cr.fill()
            self.y += 28
        self.y += 14
        self.texto("Os prints mostram a saída real dos comandos, desenhada em um terminal VTE. Comandos interativos "
                   "(<tt>exec -it</tt>, <tt>edit</tt>, <tt>-w</tt>) foram trocados por equivalentes não interativos; "
                   "mensagens repetidas de espera aparecem como foram emitidas. A senha do banco foi omitida.",
                   "Sans 8.5", cor=CINZA)

# ---------------------------------------------------------------- conteudo
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r'<span font_family="Monospace" size="90%">\1</span>', s)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)

def ler_respostas():
    md = (RAIZ / "respostas/atividade-final.md").read_text()
    secoes = {}
    for bloco in re.split(r"^## ", md, flags=re.M)[1:]:
        titulo, corpo = bloco.split("\n", 1)
        itens, atual = {}, None
        for linha in corpo.split("\n"):
            m = re.match(r"^(\d)\. (.*)$", linha)
            if m:
                atual = int(m[1]); itens[atual] = [m[2]]
            elif atual and re.match(r"^   - ", linha):
                itens[atual].append("\n• " + linha.strip()[2:])
            elif atual and re.match(r"^\s{3,}\S", linha):
                itens[atual].append(" " + linha.strip())
            elif atual and linha.startswith("**"):
                atual = None
        secoes[titulo.split(":")[0]] = {k: inline("".join(v)) for k, v in itens.items()}
    return secoes

R = ler_respostas()

ETAPAS = [
 (0, "Preparação", 5, "Garantir que o cluster está saudável e criar o espaço de trabalho da atividade.",
  ["O que significa o comando set-context do passo 0.4? O que mudaria sem ele?", "Para que serve o namespace?"],
  [("00-preparacao", "cluster, imagens da API, memória e criação do namespace atividade")]),
 (1, "Pods", 10, "Criar e investigar Pods, e comprovar por que um Pod isolado é frágil.",
  ["Quais são os quatro campos de todo manifesto e o que significam?",
   "Em qual parte do kubectl describe se descobre o que aconteceu com um Pod?",
   "Por que o Pod pod-yaml não voltou depois de apagado? O que seria necessário?"],
  [("01-pods", "passos 1.1 e 1.2: criar e investigar o pod-aluno"),
   ("01-pods-yaml", "pod-yaml.yaml preenchido; get pods logo depois de apagar o pod-yaml")]),
 (2, "Deployments, escala, rolling update e rollback", 15,
  "Ter réplicas, self-healing, escala e atualização de versão sem derrubar a aplicação.",
  ["Qual é a relação entre Deployment, ReplicaSet e Pod?",
   "Por que o selector.matchLabels precisa casar com os labels do template?",
   "Por que os 3 Pods antigos continuaram Running no deploy com imagem inexistente?",
   "Por que o ReplicaSet antigo continua existindo depois do rolling update?",
   "Por que é melhor alterar replicas no arquivo do que usar só kubectl scale?"],
  [("02a-deployment-selfhealing-escala", "passos 2.1 a 2.3: Deployment, self-healing e escala"),
   ("02b-rolling-update-rollback", "passos 2.4 a 2.6: rolling update, rollout history, erro e rollback")]),
 (3, "Services e Ingress", 15, "Dar endereço estável aos Pods e publicar três aplicações na porta 80, uma por host.",
  ["Por que Pods precisam de um Service?", "O que é o Endpoints de um Service? Como o label app=outro provou isso?",
   "Qual a diferença entre ClusterIP, NodePort, LoadBalancer e Ingress? Por que usamos Ingress?",
   "Qual é o nome DNS completo do Service site no namespace atividade?",
   "O que mudou na resposta com hello em 0 réplicas? Por quê?"],
  [("03a-services", "passos 3.1 a 3.3: Services e balanceamento de dentro do cluster"),
   ("03b-endpoints-labels", "passo 3.4: endpoints e labels"),
   ("03c-ingress-host", "passo 3.5: get svc, get ingress e curl com cabeçalho Host"),
   ("03d-replicas-describe", "passos 3.6 e 3.7: 1 e 0 réplicas; describe do Ingress")]),
 (4, "PostgreSQL com Secret, StatefulSet e PVC", 15,
  "Subir um banco com identidade estável e volume persistente, com a senha em um Secret.",
  ["Qual a diferença entre Deployment e StatefulSet? Quando usar cada um?",
   "Por que o Pod se chama postgres-0 e não tem sufixo aleatório?",
   "Quem criou o volume do banco? Onde ele está de verdade?",
   "Por que só a senha está em um Secret? O que se sabe sobre a segurança do Secret?",
   "Para que serve a readinessProbe do banco?"],
  [("04-postgres", r"Secret, StatefulSet, Pods, PVC, PV e \dt")]),
 (5, "A API com ConfigMap, probes e resources", 15,
  "Colocar a API no ar, configurada por ConfigMap e Secret, com probes e limites.",
  ["O que o envFrom faz? Que variável vem do Secret e por quê?",
   "Qual a diferença entre startupProbe, readinessProbe e livenessProbe?",
   "Qual a diferença entre requests e limits? O que pode acontecer sem limite de memória?",
   "Por que começamos com 1 réplica em vez de 3?", "Por que a aplicação acha o banco só com a palavra postgres?"],
  [("05a-api", "passos 5.1 a 5.3: app.yaml, app-ingress.yaml e aplicação"),
   ("05b-testes", "os quatro curl do passo 5.4, a tabela criada e get all,pvc,ingress")]),
 (6, "Resiliência, atualização e configuração", 20,
  "Provar balanceamento, self-healing, persistência, deploy, rollback e mudança de configuração.",
  ["Em 6B, por que podem aparecer 503? Que recurso evita isso em atualizações?",
   "Em 6C, por que as tarefas sobreviveram? O que apagaria os dados?",
   "Em 6D, qual característica da readinessProbe protege o rolling update?",
   "Depois do rollout undo, qual versão ficou rodando e por quê?",
   "Em 6E, por que a mensagem não mudou sozinha? Qual comando resolveu?",
   "Em 6F, por que /api/info funciona e /api/tarefas não? A readiness deveria checar o banco?"],
  [("06A-balanceamento", "6A: três réplicas e balanceamento"), ("06B-selfhealing", "6B: self-healing da API"),
   ("06C-persistencia", "6C: persistência do banco"), ("06D-rolling-2.0", "6D: troca da versão 1.0 para a 2.0"),
   ("06D-quebrada-rollback", "6D: versão quebrada, rollback e rollout history"),
   ("06E-configmap", "6E: antes e depois do rollout restart"), ("06F-readiness", "6F: API sem o banco")]),
]

FRASE_25 = ("<b>O que aconteceu no passo 2.5:</b> o Pod novo ficou em ImagePullBackOff porque a imagem não existe, os 3 "
            "antigos continuaram Running e o <tt>rollout undo</tt> voltou para a nginx:1.27-alpine.")
YAMLS = ["pod-yaml.yaml", "deploy-site.yaml", "site-service.yaml", "hello.yaml", "whoami.yaml",
         "ingress.yaml", "postgres.yaml", "app.yaml", "app-ingress.yaml"]

def montar(destino, sumario):
    d = Doc(destino, sumario)
    d.capa(); d.nova()
    d.indice()
    for n, titulo, pontos, objetivo, perguntas, prints in ETAPAS:
        d.secao(f"Etapa {n}", titulo, f"{pontos} pontos")
        d.texto(f"<b>Objetivo:</b> {html.escape(objetivo)}", depois=12)
        d.subtitulo("Perguntas e respostas")
        resp = R[f"Etapa {n}"]
        assert len(resp) == len(perguntas), (n, len(resp), len(perguntas))
        for i, p in enumerate(perguntas, 1):
            d.pergunta(i, html.escape(p, quote=False), resp[i])
        if n == 1:
            d.texto("<b>Anotações do passo 1.2:</b> Pod pod-aluno com IP 10.42.0.144, no nó cranio-mcr-a520m-dxv3. "
                    "Eventos: Scheduled, Pulling, Pulled, Created e Started.")
        if n == 2:
            d.texto(FRASE_25)
        d.y += 6
        d.subtitulo("Evidências", 150)
        for nome, legenda in prints:
            d.imagem(nome, legenda)

    d.secao("Etapa 7", "Reflexão final", "5 pontos")
    perguntas = ["Desenhe o caminho completo de uma requisição a /api/tarefas, nomeando os recursos Kubernetes.",
                 "O que é estado desejado? Dê um exemplo da atividade.",
                 "Por que a API de tarefas escala facilmente e o WordPress não?",
                 "Cite três erros que você cometeu (ou quase cometeu) e como os descobriu."]
    d.pergunta(1, perguntas[0], "O caminho está no diagrama abaixo.")
    d.diagrama()
    for i in (2, 3, 4):
        d.pergunta(i, perguntas[i - 1], R["Etapa 7"][i])
    d.texto("<b>Limpeza:</b> o namespace atividade continua no ar para conferência. Depois que o professor vir as "
            "evidências: <tt>kubectl delete namespace atividade</tt> e "
            "<tt>kubectl config set-context --current --namespace=default</tt>.")

    d.secao("Bônus", "Desafios extras", "até 10 pontos")
    extras = ["Apague o ReplicaSet atual do Deployment site. O que acontece?",
              "Mude para 5 réplicas com kubectl edit e reaplique o arquivo. Quantas ficam?",
              "Reduza o limite de memória da API para 256Mi e observe o Pod.",
              "Troque a senha no Secret e reinicie a API. Precisa mudar o PostgreSQL?"]
    for i, p in enumerate(extras, 1):
        d.pergunta(i, p, R["Desafios extras"][i])
    d.y += 6
    d.subtitulo("Evidências", 150)
    d.imagem("bonus-1-2", "extras 1 e 2: ReplicaSet apagado; edit seguido de apply")
    d.imagem("bonus-3-memoria", "extra 3: limite de 256Mi")
    d.imagem("bonus-4-senha", "extra 4: troca da senha")

    d.secao("Anexo A", "Arquivos YAML finais da pasta atividade")
    for arq in YAMLS:
        d.codigo(arq)

    d.secao("Anexo B", "Estado atual do ambiente")
    d.texto("Capturado depois de todas as etapas e dos desafios extras. A API está na imagem 1.0 porque o desafio "
            "extra 3 terminou com a reaplicação do app.yaml.", depois=12)
    d.imagem("07-estado-final", "namespaces, Pods, Services, Ingress, PVC e testes das quatro aplicações")
    d.moldura(); d.surf.finish()
    return d

with tempfile.NamedTemporaryFile(suffix=".pdf") as rascunho:
    marcas = montar(rascunho.name, [("", "", 0)] * 11).marcas    # 1a passada: descobre as paginas
final = montar(str(RAIZ / "entrega/atividade-final.pdf"), marcas)
print("paginas:", final.pagina, "prints:", final.figura)
for m in final.marcas: print(*m, sep=" | ")
