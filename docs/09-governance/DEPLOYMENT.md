# Deployment — repositório documental

## Escopo
Este plano cobre apenas GitHub, documentação e CI. Não existe deployment de aplicação nesta fase.

## Fluxo
- Branch de trabalho com ID de incremento estável.
- Commits pequenos e descritivos.
- Pull Request para `main`.
- GitHub Actions com permissões mínimas de leitura.
- Auditoria de conteúdo, diffs, privacidade, links e evidências.
- Merge somente após aprovação explícita e CI verde.

## CI
O workflow `.github/workflows/docs-quality.yml` roda em pull_request e push para main. O job executa o validador documental, verificação sintática Python e `git diff --check`. As actions externas são fixadas por SHA de commit verificado:
- `actions/checkout` v7.0.1 — `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- `actions/setup-python` v7.1.0 — `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`.

O repositório público pode usar GitHub Actions conforme cotas e políticas vigentes do GitHub. O workflow não requer secrets nem serviço pago de terceiros.

## Sem deploy
Não configurar domínio, hospedagem, DNS, checkout, aplicação, API ou integração comercial. Nenhum segredo deve ser criado ou armazenado para esta fase.
