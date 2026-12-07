# Módulo 02: respostas dos desafios

1. Deployment `api` com `traefik/whoami` e 2 réplicas: IPs `10.42.0.22` e `10.42.0.23` (`kubectl get pods -o wide`).
2. `rollout undo --to-revision=1` trouxe de volta a `nginx:1.25-alpine`, a imagem do primeiro deploy.
3. Ao apagar o ReplicaSet atual, o Deployment o recriou na hora, com 3 Pods novos: o estado desejado do
   Deployment inclui a existência desse ReplicaSet.
4. Após `kubectl edit` o Deployment ficou com 5 réplicas; ao reaplicar o `deploy.yaml` voltou para **3**
   (e para a imagem `1.25`, que é a do arquivo). O arquivo é a fonte da verdade.

## Observação desta execução
`kubectl delete pod $(kubectl get pods -l app=web -o name | head -1)`, como está no material, dá erro nesta
versão do kubectl, porque `-o name` já devolve `pod/<nome>`. Usamos `kubectl delete $(...)`.
