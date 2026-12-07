#!/usr/bin/env bash
# Modulo 01 (passos 1-5) e modulo 05 (passo 1), adaptados de EC2/dnf para Linux Mint/apt.
# Uso: sudo bash scripts/00-instalar.sh
set -euo pipefail

[ "$(id -u)" -eq 0 ] && [ -n "${SUDO_USER:-}" ] || { echo "Rode com: sudo bash $0"; exit 1; }
HOME_USUARIO=$(getent passwd "$SUDO_USER" | cut -d: -f6)

echo "== Portas =="
ss -tlnp | grep -E ':(80|443|6443) ' || echo "OK: portas 80, 443 e 6443 livres"

echo "== Utilitarios e Docker =="
apt-get update || echo "AVISO: algum repositorio de terceiros falhou; seguindo com os demais"
apt-get install -y git bash-completion curl docker.io
systemctl enable --now docker
usermod -aG docker "$SUDO_USER"

echo "== K3s =="
curl -sfL https://get.k3s.io | sh -

echo "== kubeconfig do usuario $SUDO_USER =="
install -d -o "$SUDO_USER" -g "$SUDO_USER" "$HOME_USUARIO/.kube"
install -m 600 -o "$SUDO_USER" -g "$SUDO_USER" /etc/rancher/k3s/k3s.yaml "$HOME_USUARIO/.kube/config"

systemctl status k3s --no-pager | head -5
k3s kubectl get nodes
echo "PRONTO"
