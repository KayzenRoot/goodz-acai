# Checkpoint — GOODZ-WEB-DISCOVERY-001

Estado: APPROVED (planejamento, Source Pack v1.0).
Data da aprovação do proprietário: 28/11/2026. [Context Lock](CONTEXT_LOCK.md).

Baseline de preservação pública: 7c2ea7b34f0ec3d674c0d82463e096c8b6988701.
Head documental auditado e aprovado pelo proprietário: a8fc1601293a7730a4c5f5dfc0c610bfd4238b0d (PR #4).
O registro de fechamento é promovido exclusivamente pelo merge autorizado da PR #4 após CI verde; SHA efetivo do merge e releitura de main são comprovados no registro remoto da PR. Não confundir head auditado com SHA atual de main.

## Baseline aprovada
- Estratégia evolutiva, V1 vitrine, multicanal WhatsApp/iFood/99Food, ciclo PREVIEW/PRE_LAUNCH/ACTIVE.
- Desenvolvimento no repo público; privatização somente após conclusão em ação autorizada separada.
- Next.js, React, TypeScript, App Router, export estático, arquitetura modular, mobile-first e toolchain aprovada.
- Cloudflare Pages, Direct Upload via GitHub Actions, artefato auditado com manifesto SHA-256 e release gate.
- GOODZ Urban, identidade empresarial preservada, wireframes, UX, Design System, fail-closed, allowlist e políticas de publicação.
- 24 requisitos, 20 ADRs (17 APPROVED, 2 INHERITED, 1 PENDING), [DoD](DEFINITION_OF_DONE.md), [Backlog](BACKLOG.md), [Test Plan](TEST_BENCHMARK_PLAN.md), [Audit Report](AUDIT_REPORT.md) e [Checkpoint Delta](CHECKPOINT_DELTA.md) integralmente aprovados.
- V1 técnica pode concluir em PRE_LAUNCH institucional autorizado somente com todos os gates V01–V09 satisfeitos. ACTIVE permanece separado e bloqueado até homologação e autorização comercial.

## Limites e próxima ação (registro histórico do Discovery)
WEB-ADR-017 (plano, domínio, orçamento e Access) pendente do preflight de hospedagem. Conteúdo, licenças, URLs, prioridade, SKUs e operação sujeitos aos respectivos gates. Guard histórico deve ser reconciliado antes de qualquer código. Findings e riscos do relatório permanecem registrados, não resolvidos.
Nenhum código, contratação, deploy, privatização ou alteração do arquivo privado nesta fase. Implementação NÃO AUTORIZADA. Próximo incremento necessário, somente após D08 e nova ordem do proprietário: WEB-IMP-001 (ELEVATED), governança/guard/CI. Nenhum Work Order executável emitido.

## Complemento aprovado — GOODZ-WEB-VISUAL-LOCK-001 (registro histórico)
Aprovação visual explícita do proprietário em 28/11/2026, incluindo Digital Asset Pack v1.0 e autorização de merge da PR #5 após CI final. Estado documental: APPROVED, efetivado somente pelo merge autorizado e releitura de main. [Visual Lock](VISUAL_LOCK.md), [manifesto](VISUAL_ASSET_MANIFEST.md), [auditoria](VISUAL_LOCK_AUDIT.md) e [delta visual](VISUAL_LOCK_CHECKPOINT_DELTA.md). Baseline histórica do discovery acima permanece intacta; ledger atual contém 22 ADRs (19 APPROVED, 2 INHERITED, 1 PENDING), 24 requisitos mantidos. Pacote imutável identificado pelo SHA-256 do manifesto visual, preservado na Library. Aceite visual não libera publicação, licenças, catálogo ou operação. WEB-IMP-001 continua NEXT, não autorizado; nenhum código, guard, deploy, contratação ou mudança de visibilidade nesta fase.

## WEB-IMP-001 — governança, Publication Guard e CI
Aprovação técnica e aceite do proprietário registrados em 29/11/2026 para o head auditado bc7620c6fe435dfd1f3d4a0d12e31127cfaa9f8c, PR #6. Estado: APPROVED no escopo técnico; efetivação deste checkpoint e gate V01 condicionada ao CI verde, auditoria e aceite explícito do head de fechamento, squash merge autorizado e releitura de main. Evidência final no registro remoto da PR, sem autorreferência de SHA.

- Base: 7a458a493a0e02afc91d0a4a4bf6a85fd17a2e71; Context Lock 14/14; seis commits de execução, 20 arquivos no diff técnico. [Auditoria final](https://github.com/KayzenRoot/goodz-acai/pull/6#issuecomment-7256221113), [CI técnico](https://github.com/KayzenRoot/goodz-acai/actions/runs/46263332595), [Checkpoint Delta](CHECKPOINT_DELTA-WEB-IMP-001.md).
- AC01–AC07 PASS na auditoria técnica; 36 testes reportados pelo executor e etapa remota success; findings 01–09 resolvidos no escopo vigente, nenhum HIGH/CRITICAL conhecido. Revisão remota do código e evidências, sem reexecução independente local da suíte completa.
- [Publication Policy](PUBLICATION_POLICY.md) e [allowlist](PUBLICATION_ALLOWLIST.json): allowlist vazia, SVG restrito único tipo visual suportado; raster/fontes bloqueados. Registros canônicos no ledger; CI técnico não autentica aprovação humana. Ruleset obrigatório mantido sem bypass.
- Riscos aceitos: scanner heurístico, sem pre-receive; revisão antes de push obrigatória; teste de allowlist vazia deve evoluir quando primeira entrada for autorizada; API pública pode falhar fechado; render, licenças, homologação e outros gates futuros não comprovados.
- Nenhum código da aplicação, asset real, contratação, deploy, alteração de visibilidade ou operação comercial. Checkpoint empresarial preservado. V01 somente concluído após integração verificada. WEB-IMP-002 é o próximo incremento necessário após fechamento, sem autorização de execução ou Work Order emitido neste turno.

## WEB-IMP-002 — Bootstrap Next.js e toolchain
Estado: APPROVED no escopo técnico do bootstrap; aceite explícito do proprietário em 29/11/2026. Efetivação do checkpoint digital e V02 condicionada a CI verde, auditoria e aceite explícito do head de fechamento, squash merge autorizado, releitura da main e CI pós-merge. O marcador estrutural CANDIDATE do delta não autentica aprovação humana. Evidências finais de integração no registro remoto da PR #7, sem autorreferência de SHA.

- V01 efetivado anteriormente pelo squash 4ef93565319be7f0953e62c540051004f8804c82, [fechamento da PR #6](https://github.com/KayzenRoot/goodz-acai/pull/6#issuecomment-7256327944), CI pós-merge 46265887926. Preservar registros históricos acima.
- Base 4ef93565319be7f0953e62c540051004f8804c82; head técnico 6df01f0e0adf61e86c5ccce5a4dc417fc4575da4; árvore ff4f5d05e8a01aa517495a9a0b0c22f2c599b35d. Context Lock 18/18, 29 arquivos e sete commits candidatos. [Auditoria final](https://github.com/KayzenRoot/goodz-acai/pull/7#issuecomment-7259842559), [aceite](https://github.com/KayzenRoot/goodz-acai/pull/7#issuecomment-7259867809), [CI técnico](https://github.com/KayzenRoot/goodz-acai/actions/runs/46289024234), [Checkpoint Delta](CHECKPOINT_DELTA-WEB-IMP-002.md).
- AC01–AC07 PASS no escopo auditado; findings AUD-IMP002-01/02/03 resolvidos. CI confirmou Python 74/74, Vitest 3/3, Playwright 3/3, instalação congelada, lint, typecheck, export, auditoria, comparação de builds, scan de commits e transition gate; quatro checks remotos verdes. Nenhum HIGH/CRITICAL conhecido no escopo auditado.
- Node.js 24.22.3, pnpm 12.23.0, Next.js 16.4.6, React 19.3.1, TypeScript 6.0.3 e demais dependências exatas documentadas no [README](README.md). App Router estático, TypeScript strict, Tailwind/CSS Variables, Zod e página técnica sem catálogo, compra, assets, fontes remotas ou domínio. Home HTTP 200, 404 HTTP real no servidor estático local.
- CI Linux usou checkout abbb40d08d13a6580101b7b6a76d528c000a24e5, árvore idêntica ao head técnico. Dois exports idênticos, 23 arquivos, 636182 bytes, manifesto SHA-256 58b7385c77b6689914b00be198e60e84eb81fdee219346413333efbd691cd543. Windows local reportado: 23 arquivos, 636061 bytes, manifesto SHA-256 c8cd780c4408a57e1e9a60e840a723e54f328e0886e98446603d6dcac83232dd. Igualdade demonstrada dentro de cada plataforma, não entre plataformas ou SHAs distintos.
- Riscos aceitos: scanner de export heurístico, revisão semântica de JS/RSC, caracteres de controle inválidos a fortalecer no gate de release, revisão de obrigações de distribuição LGPL/MPL e demais licenças, Chromium e dois viewports sem homologação visual/acessibilidade final. Noindex não protege acesso. Auditoria remota do código/logs, sem reexecução independente local da suíte ou bytes do export final. Auditor de export específico da árvore deste bootstrap deve evoluir com rotas e assets autorizados por futuros WOs.
- Checkpoint empresarial, guard original, allowlist vazia e proteções preservados. Nenhuma operação comercial, publicação, contratação, deploy ou privatização. V03–V09 não comprovados. WEB-IMP-003 será o próximo incremento necessário somente após fechamento e autorização própria.
