# Checkpoint Delta — GOODZ-WEB-DISCOVERY-001 (PROPOSED)

Não é checkpoint aprovado. Aplicar apenas após aceite explícito do proprietário, auditoria e CI do head vigente. Base: 7c2ea7b34f0ec3d674c0d82463e096c8b6988701; PR #4. Evidência e limitações em [Audit Report](AUDIT_REPORT.md).

## Delta proposto
- Registrar Source Pack digital v1.0 como baseline aprovada após D08, sem alterar checkpoint histórico de preservação.
- Manter 20 ADRs: 17 aprovados, 2 herdados e WEB-ADR-017 pendente de preflight. Registrar 24 requisitos e gates técnicos/comerciais.
- Aprovar explicitamente requisitos, DoD, plano de testes e sequência de backlog; confirmar distinção entre V1 técnica em PRE_LAUNCH autorizado e ACTIVE sujeito à homologação comercial.
- Manter pendências de domínio/plano/Access, assets/licenças e operação nos gates próprios; não declarar resolvidas.
- Após aceite, atualizar CHECKPOINT e status dos documentos afetados na mesma PR; CI verde no head final, merge autorizado e releitura de main. Registrar evidência objetiva do merge sem exigir que um documento contenha seu próprio SHA.
- Somente depois de D08 concluído, compilar o próximo Work Order WEB-IMP-001 (governança/guard/CI), risco ELEVATED inicial. Nenhum código de aplicação nesta PR.
