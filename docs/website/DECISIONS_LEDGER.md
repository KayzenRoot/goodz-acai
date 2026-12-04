# Decisions Ledger — GOODZ DIGITAL

Work Order GOODZ-WEB-DISCOVERY-001. [Decisões empresariais](../09-governance/DECISIONS_LEDGER.md) permanecem válidas.

| ID | Decisão | Estado | Evidência |
|---|---|---|---|
| WEB-ADR-001 | Estratégia evolutiva | APPROVED | Escolha C do proprietário |
| WEB-ADR-002 | V1 vitrine e conversão; comércio próprio futuro | APPROVED | Escolha C e aprovação do Work Order |
| WEB-ADR-003 | Conversão multicanal configurável | APPROVED | Escolha C do proprietário |
| WEB-ADR-004 | GOODZ Mood | INHERITED | ADR-001 a ADR-004 empresariais |
| WEB-ADR-005 | Preservar IDs de SKUs | INHERITED | R03 empresarial |
| WEB-ADR-006 | Mobile-first | APPROVED | Aprovação explícita da arquitetura e ferramentas complementares |
| WEB-ADR-007 | Separar interface, catálogo e canais; configuração estática | APPROVED | Aprovação explícita da arquitetura modular |
| WEB-ADR-008 | Next.js + React + TypeScript | APPROVED | Escolha B do proprietário |
| WEB-ADR-009 | Ciclo configurável: desenvolvimento protegido, pré-lançamento público, venda ativa | APPROVED | Escolha C do proprietário |
| WEB-ADR-010 | Implementar no repositório público existente; tornar privado somente após conclusão | APPROVED | Instrução do proprietário; futura mudança administrativa não executada |
| WEB-ADR-011 | WhatsApp, iFood e 99Food como canais de venda | APPROVED | Instrução do proprietário |
| WEB-ADR-012 | Fail-closed para catálogo, lançamento e canais; exportação pública por allowlist | APPROVED | Aprovação explícita das políticas de segurança/publicação em 28/11/2026 |
| WEB-ADR-013 | App Router e export estático na V1 | APPROVED | Aprovação explícita da arquitetura estática |
| WEB-ADR-014 | Tailwind CSS + CSS Variables, Zod, pnpm, ESLint, TypeScript strict, Vitest e Playwright | APPROVED | Aprovação explícita; compatibilidade e versões no preflight |
| WEB-ADR-015 | Cloudflare Pages como direção de hospedagem | APPROVED | Escolha A; sem contratação |
| WEB-ADR-016 | Direct Upload do artefato auditado via GitHub Actions | APPROVED | Aprovação explícita, condicionada ao preflight de segurança e custos |
| WEB-ADR-017 | Domínio, plano, orçamento e configuração Access | PENDING | Resolver no preflight de hospedagem antes de contratar/publicar |
| WEB-ADR-018 | UX orientada ao cardápio, wireframes e navegação móvel | APPROVED | Aprovação explícita em 28/11/2026 |
| WEB-ADR-019 | GOODZ Urban como expressão digital de GOODZ Mood | APPROVED | Escolha A; não altera masters ou paleta |
| WEB-ADR-020 | Design tokens, composição e critérios visuais Urban | APPROVED | Aprovação explícita em 28/11/2026; licenças reais pendentes |
| WEB-ADR-021 | Mockup selecionado como referência visual obrigatória GOODZ Urban | APPROVED | Aprovação explícita do proprietário; [Visual Lock](VISUAL_LOCK.md); não libera catálogo ou publicação |
| WEB-ADR-022 | Digital Asset Pack v1.0 como seleção visual de referência; masters oficiais e direção Lato | APPROVED | Aceite explícito do proprietário em 28/11/2026; [inventário](VISUAL_ASSET_MANIFEST.md); licenciamento, allowlist e homologação pendentes |

Canais escolhidos não comprovam cadastro, URL, horário nem operação. Privatização não revoga cópias públicas. Não mover originais comerciais. Critérios finais de conclusão, requisitos, plano de testes, sequência de incrementos e distinção técnica/comercial aprovados pelo proprietário em 28/11/2026. WEB-ADR-017 permanece PENDING.

## Registro canônico de publicação de assets

Registros estruturados de revisão de metadados, autorização e revogação só podem ser mantidos neste ledger. A allowlist inicia vazia. A CI valida sintaxe, âncoras, hashes e consistência; esses campos e estados escritos não autenticam autorização humana. Antes de integrar qualquer publicação, auditor independente do executor e aceite explícito do proprietário devem ser conferidos no head efetivo. Um status `REVOKED` conflitante bloqueia a entrada; registros fora deste ledger ou ocultos em comentários/fences falham fechados.

## Autorização visual institucional — 04/12/2026

Por autorização explícita do proprietário para construir a página visual GOODZ Urban, os cinco arquivos WebP listados no manifesto institucional podem ser exibidos no site como artes conceituais. A autorização se limita a esses caminhos e bytes, ao site GOODZ e ao modo PRE_LAUNCH; não aprova catálogo, produto real, composição, ingredientes, preços, disponibilidade, canais operacionais, promoção ou venda. Esta anotação registra o escopo autorizado e não declara licença de terceiros além do poder de autorização do proprietário.

## asset-metadata-review-goodz-urban-hero
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"goodz-urban-hero","asset_path":"public/brand/goodz-urban-hero.webp","asset_sha256":"3b7e977b08702ef9761bec0ec4b076aa644806c18bccb862f5db8994aff285ed","status":"REVIEWED"}
```

## asset-publication-authorization-goodz-urban-hero
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"goodz-urban-hero","asset_path":"public/brand/goodz-urban-hero.webp","asset_sha256":"3b7e977b08702ef9761bec0ec4b076aa644806c18bccb862f5db8994aff285ed","status":"APPROVED"}
```

## asset-metadata-review-goodz-visual-one
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"goodz-visual-one","asset_path":"public/brand/goodz-visual-one.webp","asset_sha256":"7b6578fa21f279ee837e4f15c45c5e22e21993e3b23018a122f0243a0b56934a","status":"REVIEWED"}
```

## asset-publication-authorization-goodz-visual-one
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"goodz-visual-one","asset_path":"public/brand/goodz-visual-one.webp","asset_sha256":"7b6578fa21f279ee837e4f15c45c5e22e21993e3b23018a122f0243a0b56934a","status":"APPROVED"}
```

## asset-metadata-review-goodz-visual-two
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"goodz-visual-two","asset_path":"public/brand/goodz-visual-two.webp","asset_sha256":"13544e6fdcce3c43b5ff66ed5b1d290cbf128128a7bf057b1a2a708165f55a03","status":"REVIEWED"}
```

## asset-publication-authorization-goodz-visual-two
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"goodz-visual-two","asset_path":"public/brand/goodz-visual-two.webp","asset_sha256":"13544e6fdcce3c43b5ff66ed5b1d290cbf128128a7bf057b1a2a708165f55a03","status":"APPROVED"}
```

## asset-metadata-review-goodz-visual-three
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"goodz-visual-three","asset_path":"public/brand/goodz-visual-three.webp","asset_sha256":"ebfe75ad8b7b88feb991f41a02a0ce9fd4b5a2bf07ab4c21a189d460b3e498f1","status":"REVIEWED"}
```

## asset-publication-authorization-goodz-visual-three
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"goodz-visual-three","asset_path":"public/brand/goodz-visual-three.webp","asset_sha256":"ebfe75ad8b7b88feb991f41a02a0ce9fd4b5a2bf07ab4c21a189d460b3e498f1","status":"APPROVED"}
```

## asset-metadata-review-goodz-urban-wall
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"goodz-urban-wall","asset_path":"public/brand/goodz-urban-wall.webp","asset_sha256":"f733057e4c1180840d9d8a016ee6ed4e052d632ca1d0feeda5e5dd1ce17bb68f","status":"REVIEWED"}
```

## asset-publication-authorization-goodz-urban-wall
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"goodz-urban-wall","asset_path":"public/brand/goodz-urban-wall.webp","asset_sha256":"f733057e4c1180840d9d8a016ee6ed4e052d632ca1d0feeda5e5dd1ce17bb68f","status":"APPROVED"}
```

## Autorização de publicação institucional — WEB-IMP-004

Em 04/12/2026, o proprietário autorizou expressamente a publicação em KayzenRoot/goodz-acai dos cinco WebP já registrados, da marca empilhada derivada e das quatro faces Lato identificadas por SHA-256, para uso institucional em PRE_LAUNCH. O aviso original SIL OFL 1.1 acompanha as fontes. O escopo inclui push na branch de trabalho, saída da PR de rascunho e CI, sem aprovação de merge, deploy ou conteúdo comercial.

## asset-metadata-review-goodz-wordmark
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"goodz-wordmark","asset_path":"public/brand/goodz-wordmark.svg","asset_sha256":"987d30b0ef9232fa111250f4e86e431c2c54a3bd0a887ec52ce9b44b857547ab","status":"REVIEWED"}
```

## asset-publication-authorization-goodz-wordmark
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"goodz-wordmark","asset_path":"public/brand/goodz-wordmark.svg","asset_sha256":"987d30b0ef9232fa111250f4e86e431c2c54a3bd0a887ec52ce9b44b857547ab","status":"APPROVED"}
```

## asset-metadata-review-latolatin-regular
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"latolatin-regular","asset_path":"public/fonts/LatoLatin-Regular.woff2","asset_sha256":"ddd4ef7f97f4361b60841d59753218a57134b0f99f5b46a9612234f1c2733ab0","status":"REVIEWED"}
```

## asset-publication-authorization-latolatin-regular
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"latolatin-regular","asset_path":"public/fonts/LatoLatin-Regular.woff2","asset_sha256":"ddd4ef7f97f4361b60841d59753218a57134b0f99f5b46a9612234f1c2733ab0","status":"APPROVED"}
```

## asset-metadata-review-latolatin-bold
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"latolatin-bold","asset_path":"public/fonts/LatoLatin-Bold.woff2","asset_sha256":"276401632a998400be8a5895038f4f72d3760d3c3d6aaf3cf445d109cb9d1540","status":"REVIEWED"}
```

## asset-publication-authorization-latolatin-bold
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"latolatin-bold","asset_path":"public/fonts/LatoLatin-Bold.woff2","asset_sha256":"276401632a998400be8a5895038f4f72d3760d3c3d6aaf3cf445d109cb9d1540","status":"APPROVED"}
```

## asset-metadata-review-latolatin-black
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"latolatin-black","asset_path":"public/fonts/LatoLatin-Black.woff2","asset_sha256":"e2c997abb38ede2240d957b57a3216882e8416b1f757f26b92128a8875e00e73","status":"REVIEWED"}
```

## asset-publication-authorization-latolatin-black
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"latolatin-black","asset_path":"public/fonts/LatoLatin-Black.woff2","asset_sha256":"e2c997abb38ede2240d957b57a3216882e8416b1f757f26b92128a8875e00e73","status":"APPROVED"}
```

## asset-metadata-review-latolatin-blackitalic
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"latolatin-blackitalic","asset_path":"public/fonts/LatoLatin-BlackItalic.woff2","asset_sha256":"cc2a117b21b3c376a97a1f7b0d6558f2e9becbe8c6b0a4fcb38437ce4b96e5bf","status":"REVIEWED"}
```

## asset-publication-authorization-latolatin-blackitalic
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"latolatin-blackitalic","asset_path":"public/fonts/LatoLatin-BlackItalic.woff2","asset_sha256":"cc2a117b21b3c376a97a1f7b0d6558f2e9becbe8c6b0a4fcb38437ce4b96e5bf","status":"APPROVED"}
```

## asset-metadata-review-ofl
```json
{"schema_version":1,"record_type":"metadata_review","record_id":"ofl","asset_path":"public/fonts/OFL.txt","asset_sha256":"bac163b7ef3044511d80804165ff7ca3df6677da83ed32f21fa6c17041d6fa28","status":"REVIEWED"}
```

## asset-publication-authorization-ofl
```json
{"schema_version":1,"record_type":"publication_authorization","record_id":"ofl","asset_path":"public/fonts/OFL.txt","asset_sha256":"bac163b7ef3044511d80804165ff7ca3df6677da83ed32f21fa6c17041d6fa28","status":"APPROVED"}
```
