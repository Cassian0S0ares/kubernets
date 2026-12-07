# Atividade Final: respostas

Prints em `prints/atividade/`, saídas em texto em `evidencias/atividade/` e YAMLs em `atividade/`.

## Etapa 0
1. `set-context --current --namespace=atividade` torna `atividade` o namespace padrão. Sem ela, os comandos iriam
   para `default`, a menos que eu usasse `-n atividade` em todos.
2. O namespace separa e organiza os recursos: nomes iguais podem existir em namespaces diferentes, e apagar o
   namespace apaga tudo o que está nele.

## Etapa 1
1. `apiVersion` (versão da API), `kind` (tipo do recurso), `metadata` (nome, labels, namespace) e `spec` (estado desejado).
2. Na seção **Events**, no final do `kubectl describe`.
3. Porque era um Pod isolado, sem dono. Para voltar sozinho precisaria de um controlador, como um Deployment.

## Etapa 2
1. `Deployment → ReplicaSet → Pods`.
2. É pelo selector que o Deployment reconhece quais Pods são dele.
3. O rolling update só remove um Pod antigo depois que um novo fica pronto. Como a imagem não existia, o novo nunca
   ficou pronto e os antigos continuaram atendendo.
4. Ele é guardado, com 0 Pods, para permitir o rollback.
5. O arquivo é a fonte da verdade: fica versionado, e o próximo `apply` não desfaz a mudança sem querer.

**2.5:** o Pod novo ficou em `ImagePullBackOff`, os 3 antigos seguiram `Running` e o `rollout undo` voltou à `nginx:1.27-alpine`.

## Etapa 3
1. Pods são descartáveis e mudam de IP; o Service dá um nome e um IP fixos e balanceia entre eles.
2. É a lista de IPs dos Pods prontos que casam com o selector. Ao trocar o label para `app=outro`, o IP do Pod saiu
   da lista e entrou o de um Pod novo criado pelo Deployment.
3. **ClusterIP:** só dentro do cluster. **NodePort:** porta 30000–32767 do nó. **LoadBalancer:** acesso externo (no
   K3s usa as portas do nó). **Ingress:** regras HTTP por host ou caminho em uma única porta 80. Usamos Ingress
   porque o laboratório do material só libera 22, 80 e 443, e assim várias aplicações dividem a porta 80.
4. `site.atividade.svc.cluster.local`.
5. Com 1 réplica todas as respostas vieram do mesmo Pod. Com 0, **503**: a rota existe, mas não há Pod pronto.

## Etapa 4
1. Deployment: Pods intercambiáveis, para aplicações sem estado. StatefulSet: identidade estável e volume próprio,
   para aplicações com estado, como bancos.
2. O StatefulSet numera os Pods (`<nome>-0`, `-1`...).
3. O `local-path-provisioner`. Os dados ficam em uma pasta do disco do nó, em `/var/lib/rancher/k3s/storage/`.
4. Só a senha é sensível. O Secret é apenas base64, não criptografia: quem tem acesso a ele consegue ler, por isso
   não vai para o Git e o acesso deve ser controlado.
5. Só marca o Pod como pronto quando o `pg_isready` confirma que o banco aceita conexões.

## Etapa 5
1. `envFrom` injeta todas as chaves do ConfigMap como variáveis. `DB_PASSWORD` vem do Secret porque é sensível.
2. **startup:** a aplicação já iniciou? (protege a inicialização). **readiness:** pode receber tráfego? (se falha,
   sai do Service). **liveness:** está viva? (se falha, o container é reiniciado).
3. `requests` é o que o Pod reserva; `limits` é o teto. Sem limite de memória, um vazamento pode derrubar o nó.
4. Com `ddl-auto=update`, várias réplicas podem disputar a criação das tabelas.
5. O DNS do cluster resolve `postgres` para o Service do mesmo namespace.

## Etapa 6
1. Os 3 Pods foram apagados de uma vez, então por alguns segundos não havia nenhum pronto (nesta execução apareceu
   um `504`). Em atualizações, o **rolling update** troca aos poucos.
2. Os dados estão no PVC `data-postgres-0`, que não é apagado junto com o Pod nem com o StatefulSet. Apagar o PVC
   (ou o namespace) apagaria os dados.
3. A readiness só coloca o Pod novo no Service quando a aplicação responde. **Porém, nesta execução houve falhas**
   (um `502` e um `504` em 42 requisições): a readiness cuida da entrada do Pod novo, não da saída do antigo. No
   módulo 06, um `preStop` de 10 s eliminou as falhas (101 de 101 com `200`).
4. A **2.0**: o `undo` volta à revisão anterior à `9.9`, que era a 2.0.
5. Variáveis de ambiente são lidas na criação do container. Resolveu o `kubectl rollout restart`.
6. `/api/info` não usa o banco; `/api/tarefas` usa, e deu `500`. **A favor** de checar o banco na readiness: não
   enviar tráfego a quem não consegue atender. **Contra:** se o banco cai, todas as réplicas saem do Service, até
   as rotas que não dependem dele. Eu deixaria o banco fora e trataria o erro na aplicação.

## Etapa 7
1. Caminho de `curl -H "Host: tarefas.local" http://localhost/api/tarefas`:

       cliente → Traefik :80 → Ingress "tarefas" → Service tarefas → Pod do Deployment tarefas
                 (configurado por ConfigMap tarefas-config e Secret db-secret)
               → Service postgres (headless) → postgres-0 (StatefulSet) → PVC data-postgres-0

2. Estado desejado é o que eu declaro que deve existir. Exemplo: apaguei um Pod do `site` e outro foi criado para
   manter 3.
3. A API não guarda estado no Pod (tudo fica no PostgreSQL), então réplicas são intercambiáveis. O WordPress grava
   arquivos em um volume `ReadWriteOnce`, que as cópias precisariam compartilhar.
4. Problemas encontrados durante o curso (os dois primeiros nos módulos 02 e 06, o terceiro também no bônus 4) e como foram descobertos:
   - `kubectl delete pod $(... -o name)` deu erro, pois o nome já vinha como `pod/...` (mensagem do kubectl).
   - Um rollout para `tarefas:1.0` travou: o status e os Events mostraram tentativa de baixar a imagem da internet;
     o log do K3s mostrou que o kubelet a apagou por disco em 85%.
   - Depois de trocar o Secret, o Pod novo entrou em `CrashLoopBackOff`; `logs --previous` mostrou
     `password authentication failed`.

## Desafios extras
1. O Deployment recriou o ReplicaSet e os 3 Pods, porque ele faz parte do estado desejado.
2. Ficaram **3**: o `apply` do arquivo sobrescreveu as 5 réplicas do `edit`.
3. Com 256Mi os Pods continuaram `Running`, com 0 restarts e sem `Last State`: não houve `OOMKilled` sem carga.
4. Sim, é preciso mudar o PostgreSQL (`ALTER USER`): ele só lê `POSTGRES_PASSWORD` ao criar o banco.

## Limpeza (ainda não feita)
O material pede para apagar só depois que o professor vir as evidências:

    kubectl delete namespace atividade
    kubectl config set-context --current --namespace=default
