# Migration Log

## 2026-11-28 — GOODZ-REPO-PRESERVATION-001

- Inspecionado `KayzenRoot/goodz-acai`: repositório público, sem arquivos, branches ou commits antes do bootstrap; permissão administrativa e de escrita confirmada.
- Criado commit inicial de bootstrap com README: `e36018330ccc743101e261db17a0bae9fbc8d106`.
- Criada branch `docs/source-pack-v1.0` a partir de main.
- Selecionados 12 arquivos originais e preservados na Library privada em `/GOODZ_ACAI/Originals/`.
- SHA-256 calculados para os arquivos materializados e registrados em SOURCE_INVENTORY.
- Duplicatas de Finance, Operations, Management e Adesivos/Lacres v2.0 comparadas por hash; conteúdo idêntico.
- MBP-01 e MOP-01 DOCX avulsos comparados com membros equivalentes do ZIP; conteúdo idêntico.
- PDF avulso do Manual Completo comparado com o PDF homônimo dentro do ZIP; conteúdo diferente. Ambos preservados.
- Não foram publicados workbooks, ZIPs, PDFs ou DOCX no repositório público. O inventário e resumos públicos não expõem receitas, preços, contatos ou margens.
- GOODZ Menu master ideas e artefato de auditoria/landing page foram excluídos por ambiguidade de escopo e por se referirem a produto digital/website; não foram incorporados.
- Foto do antigo logo da pastelaria foi excluída do escopo GOODZ AÇAÍ.
- Nenhum arquivo original foi alterado.
- Nenhum site ou aplicação foi planejado ou implementado.

## Revalidação final
- Library privada: 12/12 arquivos materializados nesta revisão; tamanho, SHA-256 e Git blob IDs coincidem com o manifesto. CRC de ZIP/XLSX/DOCX PASS.
- Repositório privado `KayzenRoot/goodz-acai-private`, head `2ac4ee702d17ff2a496ad97769d56631cb9f3451`: árvore recursiva completa, não truncada; 12/12 caminhos, tamanhos e Git blob IDs correspondem ao manifesto.
- Clone limpo no head de correção `0cd7311955bcd47dd04a4280eac18651862b2d95`: 12/12 originais, 19/19 testes, auditor estrutural, scanner heurístico e `git diff --check` PASS. A comparação entre esse head e `2ac4ee7` mostra dois commits posteriores, ambos somente documentais; nenhum original, manifesto, script ou teste foi alterado.
- Repositório público: 10 commits da PR #1 inspecionados. Não foram encontrados padrões de segredo, emails, telefones ou valores comerciais. O alerta de caminho local no primeiro commit é falso positivo do literal usado pelo próprio guard para detectar caminhos sandbox; o código foi posteriormente corrigido para construir o marcador por fragmentos.
- Revalidação da Library e da árvore privada não equivale a backup independente 3-2-1. Terceira cópia sob controle do proprietário continua pendente.

## Governança
- Ruleset público `GOODZ-Main-Protection` ID `28293520`: ativo, sem bypass, PR obrigatória, resolução de conversas, histórico linear, check obrigatório e squash.
- Ruleset privado `GOODZ-Private-Archive-Protection` ID `28291723`: ativo, sem bypass, PR obrigatória, resolução de conversas, sem force-push/exclusão e squash.
- PRs #1 foram aprovadas pelo proprietário para merge após CI final e validação dos gates. O SHA de merge será obtido da metadata de cada PR.
- Nenhum site ou aplicação foi iniciado.
