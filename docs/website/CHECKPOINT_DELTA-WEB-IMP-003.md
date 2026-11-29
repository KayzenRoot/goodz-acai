# Checkpoint Delta — WEB-IMP-003 (proposta do executor)

Estado: PROPOSTO; aguardando auditoria separada e aceite explícito do proprietário no head efetivo. Este documento não promove nem altera o Checkpoint digital ou empresarial.

Promotion status: PROPOSED
Work Order: docs/website/work-orders/WEB-IMP-003.md
Repositório: KayzenRoot/goodz-acai
Branch: work/WEB-IMP-003
PR: https://github.com/KayzenRoot/goodz-acai/pull/8
Base autorizada: 542cfb10a5882255ec41b15a28ff07fc0606dd5e
Preparatory head: 6186090b242744bef49bb7f7dd70b4da17d0a1f6

## Alteração proposta para revisão

- Registrar somente a implementação técnica dos módulos puros de catálogo, política de lançamento e canais, schemas estritos, projeção pública e validação da configuração vazia no build.
- Manter V03 pendente até auditoria independente, aceite explícito e integração protegida; este delta não declara V03 APPROVED, não altera o checkpoint e não autoriza WEB-IMP-004.
- Preservar os dados reais não comerciais, a allowlist vazia, o bootstrap técnico, o 404 HTTP e todos os gates de publicação.
- Tratar IDs, conteúdos, homologações, autorizações e URLs das fixtures como sintéticos e exclusivos de testes. Nenhuma reconciliação de SKU real, autorização humana, operação, venda ou publicação é afirmada.

## Condições para qualquer fechamento futuro

Conferir o SHA da PR, todos os checks remotos, os manifestos dos builds e os bytes dos commits candidatos; realizar auditoria independente e obter aceite explícito do proprietário no mesmo head. Um novo commit invalida essa conferência. Somente depois de uma autorização própria poderá ser preparado um delta de promoção com hashes de checkpoint consistentes.

## Rollback

Após eventual squash merge autorizado da PR #8, obter o `merge_commit_sha` efetivo e confirmar sua presença em `main`. Abrir um novo PR para reverter esse commit de squash por SHA. O SHA do head da branch não substitui o SHA criado pelo squash merge. Não reescrever histórico nem usar force-push.
