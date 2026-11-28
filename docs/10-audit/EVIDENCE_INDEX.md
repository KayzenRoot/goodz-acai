# Evidence Index — GOODZ AÇAÍ

## Preservação privada
- 12 originais inventariados com tamanho e SHA-256 em `SOURCE_INVENTORY.md`.
- Library privada revalidada: 12/12 arquivos materializados; tamanho, SHA-256 e Git blob IDs coincidem com o manifesto; CRC de ZIP/XLSX/DOCX PASS.
- Repositório privado `KayzenRoot/goodz-acai-private`: PR #1 mesclada em main no commit `1314ffd948aede3a1b5eab62f560ba9992b9046d`; árvore recursiva não truncada, 12/12 caminhos/tamanhos/blob IDs coincidem com o manifesto.
- Clone limpo do head de correção privado `0cd7311`: 12/12 originais, 19/19 testes, auditor estrutural, scanner heurístico e diff check PASS.

## Estruturas verificadas
- Central de Compras: 9 abas, 2.369 fórmulas.
- Fichas Técnicas: 12 abas, 1.758 fórmulas, 32 SKUs e cinco combos.
- Engenharia Financeira: 21 abas, 4.645 fórmulas.
- Operations: 16 abas, 1.194 fórmulas.
- Management patched: 82 abas, 17.737 fórmulas.
- Manual Operações ZIP: 49 membros; identidade visual: 208 membros; adesivos/lacres v1: 150 e v2.0: 161 membros.

## CI e auditoria pública
- PR pública #1 mesclada por squash em `main`: `259d21f28cb2fe461615392ccff702da1214871f`.
- Head aprovado da PR: `bd5af01b031bb70bce81861d5ab9b48eb3d7bd6c`.
- Run #22: https://github.com/KayzenRoot/goodz-acai/actions/runs/46157401540 — PASS; Source Pack 38 arquivos, sintaxe Python e diff check PASS.
- 28 commits da PR inspecionados; zero padrões de segredo, email, valor monetário comercial ou caminho sandbox real. Falso positivo de caminho no commit inicial era literal do guard, posteriormente corrigido.
- Diff final: 38 arquivos, zero binários comerciais.

## Governança
- Ruleset público `GOODZ-Main-Protection` ID `28293520`: ativo e sem bypass.
- Ruleset privado `GOODZ-Private-Archive-Protection` ID `28291723`: ativo e sem bypass.
- AGENTS.md, TEMPLATES.md e template de PR versionados.
- Ambas as PRs #1 mescladas.

## Limitações e riscos
A integridade de arquivos não comprova homologação física/comercial/sanitária. A terceira cópia independente não foi verificada; 3-2-1 permanece pendente. Não houve review formal de terceiro no GitHub; a aprovação do proprietário autorizou o fechamento deste marco.
