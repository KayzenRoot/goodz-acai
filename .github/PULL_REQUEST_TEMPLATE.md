## Work Order
- ID:
- Checkpoint / ADR consultado:
- Base SHA:
- Head SHA:
- Context Lock e preflight:

## Objetivo e escopo
- O que muda:
- O que não muda:
- Classificação: NECESSARY / IMPORTANT / FUTURE / OUT OF SCOPE

## Segurança e publicação
- [ ] Conteúdo revisado para publicação pública.
- [ ] Nenhuma receita, gramagem, custo, margem, cotação, contato privado ou dado pessoal.
- [ ] Nenhuma credencial, token, chave ou arquivo de ambiente.
- [ ] Nenhum original binário/comercial.
- [ ] Nenhum caminho local ou conteúdo de Library privada.
- [ ] Nenhum acesso ao repositório privado por Actions.
- [ ] Cada arquivo e seus bytes foram revisados localmente antes de stage/commit/push.
- [ ] Arquivos e diffs de cada commit candidato foram inspecionados; CI posterior não substitui essa revisão.
- [ ] Allowlist vazia ou entradas validadas contra autorização verificável; manifesto não é autorização por si só.
- [ ] Se checkpoint digital, allowlist ou `public/` mudarem: Checkpoint Delta consistente; auditoria independente e aceite explícito do proprietário serão conferidos no head efetivo antes do merge. CI não substitui esses atos, e o proprietário autor da PR não faz review formal da própria PR.
- [ ] Checkpoint empresarial preservado; promoção não depende de flag ou texto autodeclarado.

## Validação
- [ ] `python scripts/validate_source_pack.py`
- [ ] `python -m unittest discover -s tests -v`
- [ ] `python -m py_compile scripts/validate_source_pack.py tests/test_publication_guard.py tests/test_correction_delta.py`
- [ ] `git diff --check`
- [ ] CI do head final concluído com sucesso.
- [ ] Links e referências conferidos.

## Evidências
- Testes / CI run:
- Scan de commits candidatos:
- Verificação técnica de transição de checkpoint/publicação:
- Arquivos:
- Diffs:
- Riscos residuais:
- Checkpoint Delta:

## Confirmações
- [ ] Não inicia site/aplicação sem Work Order separado.
- [ ] Não altera decisões aprovadas.
- [ ] Não faz merge sem autorização explícita do proprietário.
