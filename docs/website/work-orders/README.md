# Work Orders do produto digital

Cada incremento exige um Work Order versionado, autorização explícita, Context Lock, preflight, critérios de aceite e Evidence Bundle. O índice aponta para a ordem aplicável; o backlog e os registros históricos não autorizam execução por si só.

## Ordens registradas

- [WEB-IMP-001 — governança, Publication Guard e CI](WEB-IMP-001.md): APPROVED, integrado e validado na PR #6; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-001.md). A ordem não autoriza aplicação, assets reais, deploy ou incrementos seguintes.

- [WEB-IMP-002 — Bootstrap Next.js e toolchain](WEB-IMP-002.md): APPROVED, integrado e validado na PR #7; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-002.md). Nenhum asset, domínio comercial, deploy ou incremento seguinte autorizado.

- [WEB-IMP-003 — Catálogo, lançamento e canais](WEB-IMP-003.md): autorizado para execução no escopo exclusivo do Work Order, com fixtures sintéticas em testes e nenhuma liberação comercial. V03 candidato somente após evidências e auditoria; WEB-IMP-004 não autorizado.

Ordens futuras serão adicionadas a este índice somente após autorização própria. A conclusão de uma ordem não autoriza automaticamente a seguinte.
