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

## Limites e próxima ação
WEB-ADR-017 (plano, domínio, orçamento e Access) pendente do preflight de hospedagem. Conteúdo, licenças, URLs, prioridade, SKUs e operação sujeitos aos respectivos gates. Guard histórico deve ser reconciliado antes de qualquer código. Findings e riscos do relatório permanecem registrados, não resolvidos.
Nenhum código, contratação, deploy, privatização ou alteração do arquivo privado nesta fase. Implementação NÃO AUTORIZADA. Próximo incremento necessário, somente após D08 e nova ordem do proprietário: WEB-IMP-001 (ELEVATED), governança/guard/CI. Nenhum Work Order executável emitido.

## Complemento aprovado — GOODZ-WEB-VISUAL-LOCK-001
Aprovação visual explícita do proprietário em 28/11/2026, incluindo Digital Asset Pack v1.0 e autorização de merge da PR #5 após CI final. Estado documental: APPROVED, efetivado somente pelo merge autorizado e releitura de main. [Visual Lock](VISUAL_LOCK.md), [manifesto](VISUAL_ASSET_MANIFEST.md), [auditoria](VISUAL_LOCK_AUDIT.md) e [delta visual](VISUAL_LOCK_CHECKPOINT_DELTA.md). Baseline histórica do discovery acima permanece intacta; ledger atual contém 22 ADRs (19 APPROVED, 2 INHERITED, 1 PENDING), 24 requisitos mantidos. Pacote imutável identificado pelo SHA-256 do manifesto visual, preservado na Library. Aceite visual não libera publicação, licenças, catálogo ou operação. WEB-IMP-001 continua NEXT, não autorizado; nenhum código, guard, deploy, contratação ou mudança de visibilidade nesta fase.
