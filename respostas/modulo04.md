# Módulo 04: respostas

**Testes A, B e C:** o post e a imagem continuaram depois de apagar o Pod do banco (o site respondeu 500 enquanto
ele renascia), o Pod do WordPress e os dois Deployments. Os dados estão nos PVCs.

**Por que o WordPress não escala como uma API?** Ele guarda estado em disco (uploads, plugins, temas) num volume
`ReadWriteOnce`. Várias cópias precisariam compartilhar esses arquivos (ex.: EFS/NFS ou armazenamento de objetos)
e as sessões, enquanto uma API sem estado só precisa de mais réplicas.

## Desafios
1. **Trocar a senha:** alterar só o Secret não basta. A senha precisa mudar no MariaDB (`ALTER USER`), porque
   `MARIADB_PASSWORD` só é usada na criação do banco, e o WordPress precisa de `rollout restart`, porque variáveis
   de ambiente são lidas na criação do container. Antes do restart o site respondeu 500; depois, 200.
2. **`SHOW TABLES`:** 12 tabelas `wp_*`.
3. **PVC de 2Gi para 4Gi:** não permite: `only dynamically provisioned pvc can be resized and the storageclass that
   provisions the pvc must support resize`. O `local-path` não suporta expansão.
4. **Segundo WordPress:** os dois Ingress pedem a mesma rota (`/`, sem host). Só um é atendido (as 6 requisições
   caíram no primeiro, já instalado). Seria preciso um host ou caminho diferente para cada um.

## Observações
- A instalação foi feita pelo formulário `install.php` e o post/imagem pela API XML-RPC.
- Usuário e senha do admin ficam em `wordpress/.credenciais` (fora do Git).
- Após o desafio 1, a senha do `wpuser` no cluster é `WpNova456`.
