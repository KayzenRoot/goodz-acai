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
- Nenhum arquivo original foi alterado. Nenhum site ou aplicação foi planejado ou implementado.

## Revalidação final do privado
- Library privada: 12/12 arquivos materializados nesta revisão; tamanho, SHA-256 e Git blob IDs coincidem com o manifesto. CRC de ZIP/XLSX/DOCX PASS.
- Repositório privado `KayzenRoot/goodz-acai-private`: PR #1 mesclada por squash em `main`, merge commit `1314ffd948aede3a1b5eab62f560ba9992b9046d`.
- Árvore recursiva de main completa, não truncada; 12/12 caminhos, tamanhos e Git blob IDs correspondem ao manifesto.
- Clone limpo do head de correção `0cd7311955bcd47dd04a4280eac18651862b2d95`: 12/12 originais, 19/19 testes, auditor estrutural, scanner heurístico e `git diff --check` PASS. Os commits posteriores ao head de correção alteraram apenas documentos; main preserva os mesmos 12 blobs.
- A terceira cópia independente permanece pendente; a estratégia 3-2-1 não está implantada.

## Revalidação pública
- 25 commits da PR #1 inspecionados; zero padrões de segredo, email, valor monetário comercial ou caminho sandbox real.
- O alerta de caminho local no primeiro commit é falso positivo do literal usado pelo próprio guard para detectar caminhos sandbox; o código foi posteriormente corrigido para construir o marcador por fragmentos.
- A inspeção contextual do diff atual não identificou telefone ou contato privado.
- AGENTS.md, TEMPLATES.md e template de PR foram adicionados ao Source Pack público.
- Run #20 do CI público passou no head `898e200a7cc6cc673fcb89c94e0de260b758e75d`: Source Pack 38 arquivos, sintaxe Python e diff check PASS.
- A PR pública #1 aguarda CI do head final atualizado e merge autorizado pelo proprietário.

## Governança
- Ruleset público `GOODZ-Main-Protection` ID `28293520`: ativo, sem bypass, PR obrigatória, resolução de conversas, histórico linear, check obrigatório e squash.
- Ruleset privado `GOODZ-Private-Archive-Protection` ID `28291723`: ativo, sem bypass, PR obrigatória, resolução de conversas, sem force-push/exclusão e squash.
- Nenhum site ou aplicação foi iniciado.
