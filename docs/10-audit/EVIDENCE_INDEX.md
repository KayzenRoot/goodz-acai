# Evidence Index — GOODZ AÇAÍ

## Arquivos originais e preservação
- `SOURCE_INVENTORY.md`: 12 arquivos originais, tamanhos, SHA-256, classificação e proveniência.
- `PRIVATE_ARCHIVE_MANIFEST.md`: Library privada e repositório privado de preservação.
- Revalidação da Library em 28/11/2026: 12/12 arquivos materializados; tamanhos, SHA-256 e Git blob IDs coincidem com o manifesto privado; CRC dos ZIP/XLSX/DOCX PASS.
- Repositório privado `KayzenRoot/goodz-acai-private`: PR #1 mesclada em main no commit `1314ffd948aede3a1b5eab62f560ba9992b9046d`; árvore recursiva não truncada, 12/12 caminhos/tamanhos/blob IDs coincidem com o manifesto.
- Clone limpo privado no head de correção `0cd7311955bcd47dd04a4280eac18651862b2d95`: 12/12 originais, 19/19 testes, auditor estrutural, scanner heurístico e `git diff --check` PASS. Os commits posteriores foram documentais e a árvore de main mantém os mesmos 12 blobs.

## Estruturas verificadas
- Central de Compras v1.0: 9 abas, 2.369 fórmulas e 38 registros de fornecedores/canais.
- Fichas Técnicas v1.0: 12 abas, 1.758 fórmulas, 32 SKUs e cinco combos.
- Engenharia Financeira v1.0: 21 abas, 4.645 fórmulas e 74 linhas de precificação por canal.
- Operations v1.0: 16 abas, 1.194 fórmulas, 42 equipamentos/alternativas, 20 fornecedores de equipamentos e 17 tarefas de manutenção.
- Management v1.0 patched: 82 abas, 17.737 fórmulas.
- Manual Operações v1.0: 49 membros no ZIP, incluindo 16 POPs e 16 formulários.
- Identidade visual v1.0: 208 membros no ZIP.
- Adesivos/Lacres v1: 150 membros; v2.0: 161 membros.

## Registros vazios e modelos
A aba de temperaturas do Operations possui 100 linhas disponíveis para registro, sem medições operacionais preenchidas. As abas de homologação e validação também contêm campos-modelo ainda não aprovados.

## CI e auditoria pública
- PR #1: https://github.com/KayzenRoot/goodz-acai/pull/1
- Run #10: https://github.com/KayzenRoot/goodz-acai/actions/runs/46141345412 — PASS no head `499414a3d44b337d83d9ea6eea7dbfeccbe9bd53`.
- Run #17: https://github.com/KayzenRoot/goodz-acai/actions/runs/46157068915 — PASS no head `772f810c1a7f21a827e5ffbc73677242e546a8f0`; Source Pack 38 arquivos, sintaxe Python e `git diff --check` PASS.
- 10 commits da PR inspecionados. Nenhum padrão de segredo, email, telefone ou valor monetário comercial encontrado. O único falso positivo de caminho local é um literal de teste/guard no código inicial, posteriormente corrigido; não representa arquivo ou caminho local publicado.
- Diff público da versão-base: 35 arquivos, zero binários comerciais, zero padrão de segredo, zero email, zero valor monetário comercial.

## Governança
- Ruleset `GOODZ-Main-Protection` (ID `28293520`) ativo, sem bypass, check obrigatório e merge squash.
- AGENTS.md, TEMPLATES.md e template de PR adicionados nesta atualização.
- Ruleset privado `GOODZ-Private-Archive-Protection` (ID `28291723`) ativo e sem bypass; PR privada #1 mesclada.

## Limitações
Hashes e árvore Git provam identidade/integridade dos arquivos, não conformidade física das artes. Contagem de fórmulas e abas prova estrutura, não validade das premissas. A auditoria não substitui homologação comercial, sanitária ou jurídica. A terceira cópia independente de backup permanece pendente; 3-2-1 não está implantado.
