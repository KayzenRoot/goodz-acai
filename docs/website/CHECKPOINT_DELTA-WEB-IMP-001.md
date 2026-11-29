# Checkpoint Delta proposto — WEB-IMP-001

Estado: PROPOSTO; requer auditoria independente e aceite explícito antes de promover qualquer checkpoint. Não altera nem substitui `docs/website/CHECKPOINT.md` ou o checkpoint empresarial.

## Base e autorização

- Repositório público: `KayzenRoot/goodz-acai`.
- Base `main`: `7a458a493a0e02afc91d0a4a4bf6a85fd17a2e71`.
- Head preparatório autorizado: `2e520a8f8c31bd0f957376d3ed579dcaaeb90821`.
- Branch e PR preservadas: `work/WEB-IMP-001`, PR #6.
- Work Order: `docs/website/work-orders/WEB-IMP-001.md`, risco ELEVATED.
- Context Lock revalidado; 14 fingerprints de Git blob da base conferidos. O checkpoint histórico Discovery/Visual Lock e seus hashes não foram modificados.

## Delta técnico candidato

- Reconciliar instruções de agentes, README, segurança, contribuição, assets, template de PR e backlog para distinguir preservação histórica, decisões digitais aprovadas e o escopo limitado do Work Order.
- Fortalecer o guard sem dependências novas: paths/tipos fechados, blobs do índice e worktree, arquivos staged/untracked, UTF-8, links, hashes, padrões de segredo/dados privados, symlinks/gitlinks e validação de árvores de commits candidatos.
- Criar a política de publicação e manifesto versionado com allowlist vazia. O validador de assets implementado é restrito a SVG; todos os outros formatos permanecem bloqueados.
- Manter o workflow obrigatório, Python 3.12, Actions pinadas, `contents: read`, checkout sem credenciais persistentes, testes e scan de histórico candidato.
- Nenhum código de aplicação, asset real, segredo, dado empresarial privado, serviço, deploy ou mudança de proteção é parte deste delta.

## Evidências esperadas para auditoria

O executor registra AC01–AC07, comandos e exit codes, revisão de cada arquivo e commit candidato, resultados positivos/negativos/de regressão, SHA final e check remoto na PR #6. A evidência publicada não inclui dados privados. CI verde é evidência técnica, não auditoria independente nem autorização de merge.

## Estado de gate

- V01: candidato; não aprovado neste documento.
- Checkpoint: permanece no estado histórico vigente até auditoria e decisão explícita.
- Merge, promoção, deploy, alteração de visibilidade e WEB-IMP-002: não autorizados por este delta.

## Rollback

Após eventual merge autorizado, reverter o commit desta PR por commit de revert revisado. Não reescrever histórico, não usar force-push. A allowlist inicial vazia mantém assets reais bloqueados durante e após a reversão.
