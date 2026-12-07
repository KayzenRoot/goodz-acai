# Work Orders do produto digital

Cada incremento exige um Work Order versionado, autorização explícita, Context Lock, preflight, critérios de aceite e Evidence Bundle. O índice aponta para a ordem aplicável; o backlog e os registros históricos não autorizam execução por si só.

## Ordens registradas

- [WEB-IMP-001 — governança, Publication Guard e CI](WEB-IMP-001.md): APPROVED, integrado e validado na PR #6; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-001.md). A ordem não autoriza aplicação, assets reais, deploy ou incrementos seguintes.

- [WEB-IMP-002 — Bootstrap Next.js e toolchain](WEB-IMP-002.md): APPROVED, integrado e validado na PR #7; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-002.md). Nenhum asset, domínio comercial, deploy ou incremento seguinte autorizado.

- [WEB-IMP-003 — Catálogo, lançamento e canais](WEB-IMP-003.md): auditoria técnica APPROVED e aceite do proprietário registrado; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-003.md). V03 efetivado somente após CI, auditoria e aceite do head final, merge e validação da main. Fixtures sintéticas em testes, nenhuma liberação comercial. A ordem não autoriza mudanças fora de seu escopo nem WEB-IMP-005.

- [WEB-IMP-004 — Design System Urban e shell institucional](WEB-IMP-004.md): Work Order versionado antes da implementação. Execução técnica proposta na branch `work/WEB-IMP-004`; publicação de assets não autorizada, V04 pendente e delta de checkpoint somente proposto. Aguarda auditoria independente e aceite visual; não autoriza WEB-IMP-005.

- [WEB-IMP-005 — Preview local do cardápio](WEB-IMP-005.md): AUTHORIZED — Work Order completa versionada na branch `work/WEB-IMP-005` (PR #17, head `1b9b666`), autorizada pelo proprietário Clayton em 07/12/2026 às 16:02 -03 ("Aprovo tudo pode fazer"); aceite do head efetivo registrado. Merge continua travado: Issue #11 aberta e ensaio de leitor de tela (AC03) pendente. Incremento em execução na Issue #12.

Ordens futuras serão adicionadas a este índice somente após autorização própria. A conclusão de uma ordem não autoriza automaticamente a seguinte.
