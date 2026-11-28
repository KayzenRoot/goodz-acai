# Contribuindo com a documentação GOODZ

1. Leia README, SOURCE_HIERARCHY, SCOPE e DECISIONS_LEDGER antes de alterar conteúdo.
2. Trabalhe em branch; não faça commits diretos em main após o bootstrap.
3. Use um arquivo por assunto, nomes estáveis e português brasileiro.
4. Não alterar receita, preço, fornecedor, margem, temperatura ou status de homologação sem evidência.
5. Não sobrescrever originais nem remover históricos.
6. Atualize SOURCE_INVENTORY, MIGRATION_LOG e CHECKPOINT quando fontes mudarem.
7. Faça revisão público/privado antes de cada commit.
8. Execute `python scripts/validate_source_pack.py` e `git diff --check`.
9. Abra PR com base/head SHA, arquivos, fontes, testes, riscos e Checkpoint Delta.
10. Não incluir site ou aplicação sem novo escopo e autorização explícita.
