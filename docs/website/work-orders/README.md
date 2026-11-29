# Work Orders do produto digital

Cada incremento exige um Work Order versionado, autorização explícita, Context Lock, preflight, critérios de aceite e Evidence Bundle. O índice aponta para a ordem aplicável; o backlog e os registros históricos não autorizam execução por si só.

## Ordens registradas

- [WEB-IMP-001 — governança, Publication Guard e CI](WEB-IMP-001.md): APPROVED, integrado e validado na PR #6; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-001.md). A ordem não autoriza aplicação, assets reais, deploy ou incrementos seguintes.

- [WEB-IMP-002 — Bootstrap Next.js e toolchain](WEB-IMP-002.md): APPROVED, integrado e validado na PR #7; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-002.md). Nenhum asset, domínio comercial, deploy ou incremento seguinte autorizado.

- [WEB-IMP-003 — Catálogo, lançamento e canais](WEB-IMP-003.md): auditoria técnica APPROVED e aceite do proprietário registrado; [delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-003.md). V03 efetivado somente após CI, auditoria e aceite do head final, merge e validação da main. Fixtures sintéticas em testes, nenhuma liberação comercial; WEB-IMP-004 não autorizado.

Ordens futuras serão adicionadas a este índice somente após autorização própria. A conclusão de uma ordem não autoriza automaticamente a seguinte.
