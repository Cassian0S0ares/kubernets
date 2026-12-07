# Uso: source scripts/lib.sh
#   p mod01/01-portas <<'FIM'
#   comando 1
#   comando 2
#   FIM
# Executa os comandos (um por linha), salva a saida em evidencias/ e o print em prints/.
RAIZ=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
export KUBECONFIG=$HOME/.kube/config

# o grupo docker so vale em sessoes novas; sg aplica na sessao atual
docker() { sg docker -c "docker $(printf '%q ' "$@")"; }
sudo() { command sudo -n "$@"; }
curl() { command curl --no-progress-meter "$@"; }

p() {
  local nome=$1 log="$RAIZ/evidencias/$1.txt" cmd
  mkdir -p "$(dirname "$log")" "$(dirname "$RAIZ/prints/$1")"
  : > "$log"
  while IFS= read -r cmd; do
    printf '\033[1;32m%s@%s\033[0m:\033[1;34m%s\033[0m$ %s\n' "$USER" "$(hostname)" "${PWD/#$HOME/\~}" "$cmd" >> "$log"
    eval "$cmd" >> "$log" 2>&1 < /dev/null
  done
  python3 "$RAIZ/scripts/render.py" "$log" "$RAIZ/prints/$nome.png"
  sed -i 's/\x1b\[[0-9;]*m//g' "$log"
  echo "===== $nome"
  cat "$log"
}

# print de uma pagina web com o Firefox headless: web nome url [largura,altura]
web() {
  mkdir -p "$(dirname "$RAIZ/prints/$1")"
  local perfil; perfil=$(mktemp -d)
  timeout 90 firefox --headless --no-remote --profile "$perfil" --window-size="${3:-1280,800}" \
    --screenshot "$RAIZ/prints/$1.png" "$2" > /dev/null 2>&1
  rm -rf "$perfil"
  ls -l "$RAIZ/prints/$1.png"
}
