# Curso de Kubernetes com K3s (execução local)

O curso foi escrito para uma EC2 na AWS. Aqui ele é executado em uma máquina local com Linux Mint 22.3.

| No material (AWS) | Aqui (local) |
|---|---|
| `dnf install` | `apt-get install` |
| IP público da EC2 | `http://localhost` |
| Volume EBS | disco local (local-path) |

## Instalação

    sudo bash scripts/00-instalar.sh
