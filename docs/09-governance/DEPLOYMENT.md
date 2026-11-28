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
O workflow `.github/workflows/docs-quality.yml` roda em pull_request e push para main. O job executa o validador documental e `git diff --check`. O repositório público pode usar GitHub Actions conforme cotas e políticas vigentes do GitHub.

## Sem deploy
Não configurar domínio, hospedagem, DNS, checkout, aplicação, API ou integração comercial. Nenhum segredo deve ser criado ou armazenado para esta fase.
