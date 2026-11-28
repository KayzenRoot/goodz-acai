# Evidence Index

## Arquivos originais
Ver SOURCE_INVENTORY.md para SHA-256, tamanhos, classificação e local de preservação.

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
- Último head integralmente auditado: `4f5790af1f050f332587004c3c1e1052de9984e4`
- GitHub Actions run #8: https://github.com/KayzenRoot/goodz-acai/actions/runs/46140238033 — PASS.
- Validador Source Pack: PASS (35 arquivos).
- Sintaxe Python: PASS.
- Fetch do SHA-base da PR: PASS.
- `git diff --check`: PASS.
- Actions externas fixadas por SHA imutável; sem aviso de runtime Node 20.
- Auditoria do diff: 0 binários bloqueados, 0 padrões de segredo, 0 emails/telefones, 0 valores monetários comerciais e 0 caminhos sandbox.

## Limitações
Hashes de ZIP provam a identidade do pacote, não a conformidade física das artes. Contagem de fórmulas e abas prova estrutura de planilha, não a validade das premissas. A auditoria do GitHub não substitui homologação comercial, sanitária ou jurídica.
