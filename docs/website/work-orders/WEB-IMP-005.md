# WEB-IMP-005 — Preview local do cardápio

Base: a4071d61be1edd12dbfe87f0e1e6260d27898886. Issue #12. Incremento inicial autorizado no planejamento: desenvolver a experiência local enquanto o conteúdo real é homologado.

## Escopo e aceite

- Listagem com categorias, detalhe e seleção explícita quando houver vários volumes, usando projeção do domínio existente em modo PREVIEW. Slug ausente recebe HTTP 404. Nenhum canal real.
- Preview acessível por loopback e identificado na interface; fixtures montadas no harness de testes. O App Router público, o modo de lançamento, os assets, as dependências e o Publication Guard ficam intactos.
- Mudanças autorizadas: este Work Order, índice, componentes de catálogo em src/components/catalog-preview e harness, estilos e testes em tests. Validar fluxo no navegador, matriz de lançamento, lint, tipos, guard, build e auditoria do export público.
- Entrega em PR draft; metadados finais, domínio, liberação comercial, deploy, merge e promoção de checkpoint ficam fora deste incremento.

## Context Lock (blobs Git da base)

- docs/website/CHECKPOINT.md | blob cab5079eba5538a0404b04ddced91490f554e7b2
- docs/website/DECISIONS_LEDGER.md | blob dbd67dbdca544937df5a1e60121d4358ace3f80b
- docs/website/SCOPE.md | blob 8d07af898e432eed1a4a51cc3bc02073be3c5777
- docs/website/DEFINITION_OF_DONE.md | blob 9a5bdebc618409ac8fb8231ac2c22ad76c8e6a40
- docs/website/ARCHITECTURE.md | blob 824c8debfeb1f97c4874a15643491ea3349285bd
- docs/website/REQUIREMENTS.md | blob 507cd6b575dd0ca34425f7497c0eb6db94686e91
- docs/website/UI_UX.md | blob 99862cdda9b564a07eb89c1c766a72cfc2b75b7e
- docs/website/PUBLICATION_POLICY.md | blob fead77a5068a4c47c80be70df25dcb3ce1a2aeb9
- src/content/release.ts | blob 799ee83546d2517e4763ab9a4e5b87c7647510de
- tests/audit_static_export.py | blob 4ee3aec5b6883aeb064748016b153fa2a406bc1f

## Continuação — canais simulados e SEO

Na mesma PR, simular a escolha de canal no detalhe após resolver uma variante elegível. Exercitar a política existente com autorização exclusivamente sintética no harness e entregar ao componente somente IDs e rótulos. Nenhum destino sai do harness. Testar confirmação, troca de volume e valores inválidos. Verificar títulos e descrições por página, noindex/nofollow e ausência de canonical e sitemap enquanto o domínio não estiver confirmado. Preservar as mesmas fronteiras de publicação e o export institucional.
