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
