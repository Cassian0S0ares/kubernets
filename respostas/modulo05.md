# Módulo 05: respostas dos desafios

1. **Campo `prioridade`:** o Hibernate criou a coluna `prioridade integer not null` sozinho (`ddl-auto=update`).
2. **App sem PostgreSQL:** o container sai com erro (`Exited (1)`, `Connection to localhost:5432 refused`). No
   Kubernetes o Pod seria reiniciado repetidamente, com espera crescente: `CrashLoopBackOff`.
3. **Imagem base:** `eclipse-temurin:21-jre` = 462 MB; `21-jre-alpine` = 296 MB. A app: 559 MB → 397 MB.
4. **Usuário não-root:** ver `tarefas/Dockerfile.nao-root`; `id` dentro da imagem mostra `uid=999(app)`.

Observações: o Spring Initializr gerou o projeto com Spring Boot 4.2.0, e o código do material compilou sem
mudanças. A porta 8081 do teste local foi publicada só em `127.0.0.1`.
