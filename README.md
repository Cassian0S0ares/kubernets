# Curso de Kubernetes com K3s (execução local)

O curso foi escrito para uma EC2 na AWS. Aqui ele é executado em uma máquina local com Linux Mint 22.3.

| No material (AWS) | Aqui (local) |
|---|---|
| `dnf install` | `apt-get install` |
| IP público da EC2 | `http://localhost` |
| Volume EBS | disco local (local-path) |

## Instalação

    sudo bash scripts/00-instalar.sh

O script usa `sudo`; o restante roda como usuário comum.

## Onde está cada coisa

| Pasta | Conteúdo |
|---|---|
| `aula/` | manifestos dos módulos 02 e 03 |
| `wordpress/` | módulo 04 |
| `tarefas/` | API Spring Boot (módulo 05) e `k8s/` (módulo 06) |
| `atividade/` | YAMLs da atividade final |
| `prints/` | imagens de cada passo |
| `evidencias/` | a mesma saída em texto |
| `respostas/` | respostas e observações por módulo |
| `scripts/` | instalação e geração dos prints |

Os prints de terminal são a saída real dos comandos desenhada em um terminal VTE fora da tela
(`scripts/render.py`); as páginas web foram capturadas com o Firefox headless.

## Atenção

- **Disco:** com 85% ou mais de uso, o Kubernetes apaga imagens sem uso, inclusive a `tarefas`, que só existe
  localmente. Para repor: `docker save tarefas:1.0 -o t.tar && sudo k3s ctr -n k8s.io images import t.tar`.
- **Rede:** as aplicações na porta 80 ficam acessíveis para outros aparelhos da rede local.
- **Parar ou remover:** `sudo systemctl stop k3s` ou `sudo /usr/local/bin/k3s-uninstall.sh`.
