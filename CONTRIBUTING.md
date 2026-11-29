# Contribuindo com a documentação GOODZ

1. Leia README, SOURCE_HIERARCHY, SCOPE e DECISIONS_LEDGER antes de alterar conteúdo.
2. Trabalhe em branch; não faça commits diretos em main após o bootstrap.
3. Use um arquivo por assunto, nomes estáveis e português brasileiro.
4. Não alterar receita, preço, fornecedor, margem, temperatura ou status de homologação sem evidência.
5. Não sobrescrever originais nem remover históricos.
6. Atualize SOURCE_INVENTORY, MIGRATION_LOG e CHECKPOINT quando fontes mudarem.
7. Revise localmente cada arquivo e seus bytes antes de stage, commit e push; CI posterior não torna seguro enviar conteúdo restrito.
8. Para mudanças do produto digital, siga o Work Order, `docs/website/PUBLICATION_POLICY.md` e os gates do Context Lock. Revise também os arquivos e diffs de cada commit candidato.
9. Execute `python scripts/validate_source_pack.py`, `python -m unittest discover -s tests -v`, `python -m py_compile scripts/validate_source_pack.py tests/test_publication_guard.py` e `git diff --check`.
10. Abra PR com base/head SHA, arquivos, fontes, testes, riscos e Checkpoint Delta.
11. Não incluir site ou aplicação sem Work Order que autorize especificamente esse incremento.
