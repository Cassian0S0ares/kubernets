# Módulo 06: resultados e desafios

## O que foi diferente do material
- **Rolling update sem `preStop`:** houve falhas (print `08`: um 502 e um 504 de 30 s em 42 requisições).
  Com `preStop` de 10 s (`tarefas/k8s/patch-prestop.yaml`), 101 de 101 requisições deram 200 (print `12`).
  Provável causa: o Traefik ainda envia tráfego a um Pod que já está desligando.
- **Self-healing:** apagando os 3 Pods de uma vez apareceram um 502 e alguns 503 antes de voltar ao 200.
- **Imagens apagadas sozinhas:** com o disco em 85%, o kubelet removeu imagens sem uso, inclusive `tarefas:1.0`
  e, depois, `tarefas:2.0`, que não existem em nenhum registry. Foi preciso liberar espaço e reimportar.

## Desafios
1. **3 réplicas desde o início (tabela apagada antes):** nesta execução os 3 Pods subiram sem erro. A disputa na
   criação da tabela que o material descreve é possível, mas não aconteceu.
2. **Bug com `System.exit(1)`:** o Pod novo sai com `Exit Code 1` e é reiniciado várias vezes (caminho para
   `CrashLoopBackOff`); os Pods antigos continuam atendendo. `logs --previous` não retornou conteúdo.
3. **Limite de 256Mi:** o Pod ficou `Running`, sem `OOMKilled`. A aplicação coube no limite
   (`MaxRAMPercentage=70`), sem carga.
4. **Troca do Secret:** não basta. O Pod novo entra em `CrashLoopBackOff` com `password authentication failed`.
   O PostgreSQL só lê `POSTGRES_PASSWORD` ao criar o banco; foi preciso `ALTER USER`.

Observação: o desafio 1 apagou a tabela, então a lista de tarefas ficou vazia no final.
Depois dele a senha do banco no cluster passou a ser `OutraSenha456`.
