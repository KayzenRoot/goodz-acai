# Checkpoint Delta — WEB-IMP-002 (proposta)

Estado: PROPOSTA para auditoria independente e aceite explícito do proprietário vinculados ao head efetivo da PR #7. Nenhuma promoção ou alteração do Checkpoint foi executada.

Promotion status: PROPOSED
Work Order: docs/website/work-orders/WEB-IMP-002.md
Repositório: KayzenRoot/goodz-acai
Branch: work/WEB-IMP-002
Base autorizada: 4ef93565319be7f0953e62c540051004f8804c82
Evidência do head final e do CI: registro vivo da [PR #7](https://github.com/KayzenRoot/goodz-acai/pull/7).

## Proposta pendente

Após validação independente do Evidence Bundle e aceite explícito do proprietário no mesmo head efetivo, propor o registro de V02 como CANDIDATE no Checkpoint digital. O executor não altera o Checkpoint e não declara V02 APPROVED.

- V01 permanece conforme o Checkpoint existente e a integração validada de WEB-IMP-001 na base autorizada.
- V02 poderá ser registrado como CANDIDATE somente se os AC01–AC07 tiverem evidência objetiva e o CI obrigatório estiver verde no head revisado.
- V03–V09 permanecem não iniciados.
- O Checkpoint empresarial GOODZ-REPO-PRESERVATION-001 permanece preservado.
- A allowlist permanece vazia; nenhum asset, catálogo, conteúdo comercial, serviço ou deploy é autorizado por este delta.

## Gates antes de qualquer promoção

A auditoria deve conferir os fingerprints, versões e integridades, arquivos/bytes e commits candidatos, testes locais, export estático, manifestos, dependências e CI remoto do head final. Qualquer novo commit invalida a conferência anterior. O aceite do proprietário é separado da review formal da PR; CI não simula auditoria nem aceite.

## Rollback

Após eventual squash merge autorizado da PR #7, obter o merge_commit_sha efetivo e confirmar sua presença em main. Abrir um novo PR para reverter esse commit de squash por SHA. O SHA do head da branch não substitui o SHA criado pelo squash merge. Não reescrever histórico, não usar force-push e não mesclar pela execução deste Work Order.
