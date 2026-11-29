# Contribuindo com o repositório público GOODZ

1. Leia as fontes canônicas do domínio afetado, o README e o Work Order versionado aplicável.
2. Trabalhe em branch; não faça commits diretos em main após o bootstrap.
3. Use um arquivo por assunto, nomes estáveis e português brasileiro.
4. Não alterar receita, preço, fornecedor, margem, temperatura ou status de homologação sem evidência.
5. Não sobrescrever originais nem remover históricos.
6. Para preservação do Source Pack, atualize SOURCE_INVENTORY e MIGRATION_LOG quando necessário. Não promova checkpoint automaticamente: proponha Checkpoint Delta e aguarde auditoria independente e aceite explícito do proprietário, ambos conferidos no head efetivo. A CI não simula nem certifica esses atos. Se o proprietário for autor da PR, seu aceite fica separado da review formal; qualquer mudança posterior de head invalida a auditoria e o aceite anteriores.
7. Revise localmente cada arquivo e seus bytes antes de stage, commit e push; CI posterior não torna seguro enviar conteúdo restrito.
8. Para mudanças do produto digital, siga o Work Order, `docs/website/PUBLICATION_POLICY.md` e os gates do Context Lock. Revise também os arquivos e diffs de cada commit candidato.
9. Execute `python scripts/validate_source_pack.py`, `python -m unittest discover -s tests -v`, `python -m py_compile scripts/validate_source_pack.py tests/test_publication_guard.py tests/test_correction_delta.py` e `git diff --check`.
10. Abra PR com base/head SHA, arquivos, fontes, testes, riscos e Checkpoint Delta.
11. Inclua software ou assets públicos somente quando o Work Order autorizar o incremento e os paths/tipos permitidos; originais comerciais e conteúdo privado continuam proibidos.
