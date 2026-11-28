# Evidence Index — GOODZ AÇAÍ

## Preservação privada
- 12 originais inventariados com tamanho e SHA-256 em `SOURCE_INVENTORY.md`.
- Library privada revalidada: 12/12 arquivos materializados; tamanho, SHA-256 e Git blob IDs coincidem com o manifesto; CRC de ZIP/XLSX/DOCX PASS.
- Repositório privado `KayzenRoot/goodz-acai-private`: PR #1 mesclada em main no commit `1314ffd948aede3a1b5eab62f560ba9992b9046d`; PR #2 de checkpoint mesclada em `d9761851863f1ce3574b18012de04051a0320b4b`; árvore recursiva não truncada, 12/12 caminhos/tamanhos/blob IDs coincidem com o manifesto.
- Clone limpo do head de correção privado `0cd7311`: 12/12 originais, 19/19 testes, auditor estrutural, scanner heurístico e diff check PASS.

## CI e auditoria pública
- PR pública #1 mesclada por squash em main: `259d21f28cb2fe461615392ccff702da1214871f`.
- PR pública #2 de checkpoint mesclada em main: `ce60569b82cc142a8a4ebbb38be3e013ddd71315`.
- Run #22: https://github.com/KayzenRoot/goodz-acai/actions/runs/46157401540 — PASS no head aprovado da PR #1.
- Run #24: https://github.com/KayzenRoot/goodz-acai/actions/runs/46157688356 — PASS no head da PR #2; Source Pack 38 arquivos, sintaxe Python e diff check PASS.
- 28 commits da PR #1 inspecionados; zero padrões de segredo, email, valor monetário comercial ou caminho sandbox real. Falso positivo de caminho no commit inicial era literal do guard, posteriormente corrigido.
- Diff público: 38 arquivos, zero binários comerciais.

## Governança
- Ruleset público `GOODZ-Main-Protection` ID `28293520`: ativo e sem bypass.
- Ruleset privado `GOODZ-Private-Archive-Protection` ID `28291723`: ativo e sem bypass.
- AGENTS.md, TEMPLATES.md e template de PR versionados.
- PRs públicas #1 e #2 e PRs privadas #1 e #2 mescladas.

## Limitações e riscos
A integridade de arquivos não comprova homologação física/comercial/sanitária. A terceira cópia independente não foi verificada; 3-2-1 permanece pendente. Não houve review formal de terceiro no GitHub; a aprovação do proprietário autorizou o fechamento deste marco.
