# Módulo 03: respostas dos desafios

1. **`hello` com 1 réplica:** as 10 requisições caem no mesmo Pod. **Com 0 réplicas:** `503 no available server`
   (a rota existe, mas o Service não tem nenhum Pod pronto).
2. **Sem o Service `hello`:** `404 page not found`. O Ingress aponta para um Service que não existe, então o
   Traefik descarta a rota.
3. **nginx em `/nginx`:** não mostra a página padrão. O Traefik repassa o caminho como chegou e o nginx procura
   `/usr/share/nginx/html/nginx`, que não existe (404, visível no `kubectl logs`).
4. **Backends:** `/hello → hello:80` (3 IPs) e `/whoami → whoami:80` (2 IPs).
