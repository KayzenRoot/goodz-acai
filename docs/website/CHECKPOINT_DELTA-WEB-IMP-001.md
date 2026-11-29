# Checkpoint Delta — WEB-IMP-001 (fechamento)

Estado: aceite do proprietário registrado em 29/11/2026 para o head técnico bc7620c6fe435dfd1f3d4a0d12e31127cfaa9f8c. Candidato estrutural de fechamento, efetivado somente por CI, auditoria e aceite explícito do head final, merge e releitura de main. Checkpoint empresarial preservado.

Promotion status: CANDIDATE
Previous checkpoint SHA-256: d27d5c9ce0dbca851c7cc0530cac5bede1e7d96f1dfbfdb1df201873e9484f2f
Candidate checkpoint SHA-256: 3a4b42713ce375187436479382f505319bdb2a8e8258d74c9b27976b79f74a67
Work Order: docs/website/work-orders/WEB-IMP-001.md

## Base e autorização

- Repositório público: `KayzenRoot/goodz-acai`.
- Base `main`: `7a458a493a0e02afc91d0a4a4bf6a85fd17a2e71`.
- Head preparatório registrado na autorização inicial: `2e520a8f8c31bd0f957376d3ed579dcaaeb90821`.
- Head auditado antes do Correction Delta 02: `941d937c7e8e299cae0bb2833ddc5d25b902cc82`.
- Branch e PR preservadas: `work/WEB-IMP-001`, PR #6.
- Work Order: `docs/website/work-orders/WEB-IMP-001.md`, risco ELEVATED.
- Context Lock revalidado; 14/14 fingerprints Git blob conferidos contra a árvore da base autorizada. O checkpoint histórico Discovery/Visual Lock e seus hashes não foram modificados.

## Delta técnico candidato

- Reconciliar instruções de agentes, README, segurança, contribuição, assets, template de PR e backlog para distinguir preservação histórica, decisões digitais aprovadas e o escopo limitado do Work Order.
- Fortalecer o guard sem dependências novas: paths/tipos fechados, blobs do índice e worktree, arquivos staged/untracked, UTF-8, links, hashes, padrões de segredo/dados privados, symlinks/gitlinks e validação de árvores de commits candidatos.
- Criar a política de publicação e manifesto versionado com allowlist vazia. O validador de assets é restrito a SVG com gramática de valores fechada; todos os outros formatos permanecem bloqueados.
- Manter o workflow obrigatório, Python 3.12, Actions pinadas, `contents: read`, checkout sem credenciais persistentes, testes e scan de histórico candidato. Promoção digital exige checkpoint/delta hash-consistente, auditoria independente e aceite explícito do proprietário no head efetivo; a CI valida apenas consistência técnica.
- Correction Delta 01: registros de asset estruturados com JSON estrito, anchors formais únicos, sem comentários, duplicatas, contradições ou status ambíguo; hash do registro não prova aprovação do proprietário.
- Correction Delta 01: tornar o README e a governança reutilizáveis entre Work Orders, permitir promoção futura por gate estrutural com revisão humana externa sem autoaprovar checkpoint, redigir paths nas mensagens e corrigir rollback para squash merge.
- Correction Delta 02: como o proprietário também é autor da PR #6, o CI não exige que ele aprove formalmente a própria PR nem exige duas contas. O gate técnico confere apenas estado aberto/não draft e base/head exatos, consistência de hashes, escopo, integridade do manifesto e registros.
- Correction Delta 02: `--transition-gate` é o comando atual; `--review-gate` permanece como alias de compatibilidade do Work Order original e não valida nem certifica aprovação humana.
- Correction Delta 02: registros ativos e revogações são canônicos somente em `docs/website/DECISIONS_LEDGER.md`; headings em outros Markdown permitidos, headings dentro de comentários/fences e registros contraditórios falham fechados.
- Correction Delta 02: auditoria independente do executor e aceite explícito do proprietário continuam necessários antes do fechamento/merge, mas são decisões humanas externas à CI e conferidas no head efetivo. O owner-author pode registrar o aceite fora da review formal; mudança de head invalida auditoria e aceite. Nenhuma regra protegida ou requisito de conta adicional foi criado.
- Nenhum código de aplicação, asset real, segredo, dado empresarial privado, serviço, deploy ou mudança de proteção é parte deste delta.

## Evidências esperadas para auditoria

O executor registra AC01–AC07, comandos e exit codes, revisão de cada arquivo e commit candidato, resultados positivos/negativos/de regressão, SHA final e check remoto na PR #6. A evidência publicada não inclui dados privados. CI verde é evidência técnica, não auditoria independente nem autorização de merge.

## Estado de gate

- V01: PASS técnico no escopo auditado; efetivação após integração validada.
- Checkpoint: candidato de fechamento; main permanece histórica até merge autorizado.
- Proprietário autorizou preparar promoção e merge da PR #6 após validação final. Exigido aceite do head efetivo conforme política vigente. Deploy, alteração de visibilidade e WEB-IMP-002 não autorizados.

## Gate reutilizável para futura promoção

O checkpoint empresarial permanece imutável neste fluxo. Para uma promoção digital futura, a PR deve alterar exatamente um Checkpoint Delta versionado com status `CANDIDATE`, SHA-256 do checkpoint anterior e candidato, e o Work Order correspondente. `CANDIDATE` e os hashes provam apenas consistência estrutural; não são aprovação humana. A CI confere PR aberta/não draft e base/head exatos, sem exigir review formal do autor nem duas aprovações. Antes de fechar/mesclar, o proprietário confere a auditoria independente e registra aceite explícito para o mesmo head efetivo. Qualquer commit posterior invalida essa conferência e exige repetição. O estágio executor manteve o checkpoint inalterado e o delta proposto. Este commit documental prepara a promoção após auditoria e aceite do proprietário; não comprova por si só a integração.

## Rollback

Após eventual squash merge autorizado, obter `merge_commit_sha` da PR e confirmar que esse SHA efetivo está em `main`. Abrir um novo PR que reverta esse commit de squash por SHA, com revisão própria. O SHA do head da branch não substitui o SHA criado pelo squash merge. Não reescrever histórico e não usar force-push. A allowlist inicial vazia mantém assets reais bloqueados durante e após a reversão.

## Auditoria e aceite de fechamento
- Auditoria técnica: [PR #6](https://github.com/KayzenRoot/goodz-acai/pull/6#issuecomment-7256221113), AC01–AC07 PASS, findings 01–09 resolvidos no escopo auditado, 14/14 fingerprints, 20 arquivos e seis commits de execução, allowlist vazia. [CI 46263332595](https://github.com/KayzenRoot/goodz-acai/actions/runs/46263332595) success no head técnico, 36 testes reportados, quatro checks remotos verdes. Nenhuma reexecução local independente da suíte.
- Aceite explícito do proprietário em 29/11/2026: auditoria, riscos residuais e delta aprovados; autorização de fechamento condicionada à validação do head final e CI verde. Não iniciar WEB-IMP-002 antes de concluir fechamento.
- Riscos residuais preservados: somente SVG restrito, licenças/raster/fontes bloqueados, scanner heurístico sem pre-receive, aceite externo à CI, revisão antes de push, API pública pode falhar fechado, adaptação futura do teste de allowlist vazia.
- O campo CANDIDATE é contrato técnico imutável deste delta; evidência de auditoria, aceite do head final e merge fica na PR #6. Não atualizar bytes após o aceite do head efetivo. Nenhuma aplicação, asset real ou deploy.
