# Work Orders do produto digital

Cada incremento exige um Work Order versionado, autorização explícita, Context Lock, preflight, critérios de aceite e Evidence Bundle. O índice aponta para a ordem aplicável; o backlog e os registros históricos não autorizam execução por si só.

## Ordens registradas

- [WEB-IMP-001 — governança, Publication Guard e CI](WEB-IMP-001.md): auditoria técnica APPROVED e aceite do proprietário registrado. [Delta de fechamento](../CHECKPOINT_DELTA-WEB-IMP-001.md); efetivação somente após CI, auditoria e aceite do head final, merge e releitura de main. A ordem não autoriza aplicação, assets reais, deploy ou incrementos seguintes.

Ordens futuras serão adicionadas a este índice somente após autorização própria. A conclusão de uma ordem não autoriza automaticamente a seguinte.
