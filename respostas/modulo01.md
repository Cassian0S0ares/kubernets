# Módulo 01: respostas dos desafios

1. **Pods no `kube-system`:** 8 (contando os 3 `helm-install-*` já em `Completed`).
2. **Versão e IP interno com um comando:** `kubectl get nodes -o wide` → `v1.37.3+k3s1`, IP `192.168.15.8`.
3. **Imagem do Traefik:** `rancher/mirrored-library-traefik:3.7.19`.
4. **Reiniciando o K3s:** os Pods continuam `Running`, sem novos restarts e com a mesma idade. Reiniciar o serviço
   reinicia o control plane, mas não derruba os containers que já estão rodando.

Adaptação local: no passo 7 o material usa o IP público da EC2; aqui o navegador abre `http://localhost`.
