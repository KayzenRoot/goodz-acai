# WEB-IMP-004 / Correction Delta C1-CI-002

**Estado:** autorizado para correção focal dos findings AUD-C1-CI-01 e AUD-C1-CI-02.
**Risco:** ELEVATED.
**Fonte de autorização:** [Correction Delta 01 na PR #10](https://github.com/KayzenRoot/goodz-acai/pull/10#issuecomment-7314619715).
**Execução:** mesmo incremento WEB-IMP-004, branch `work/WEB-IMP-004`, PR #10 mantida OPEN/DRAFT.

## Objetivo e restrições

Corrigir exclusivamente (1) a resolução transitiva vulnerável de `cross-spawn` e (2) o diagnóstico e a causa reproduzível da falha do probe de isolamento C1-CI-001. A execução real do OTS 9.3.0 com fixtures sintéticas no GitHub Actions permanece condicionada à aprovação objetiva de todos os controles de isolamento e limites.

Não implementar C2; não publicar fontes ou assets; não alterar allowlist, Publication Guard, contratos, checkpoint ou decisões aprovadas; não adicionar dependência direta artificial, infraestrutura ou formato; não usar bypass, execução sem isolamento, privilégios elevados, montagem ampla ou rede durante parsing; não retirar a PR de draft, fazer merge, deploy ou iniciar WEB-IMP-005. Se o runner impedir algum controle, conservar o fail-closed e reportar o gate como BLOCKED com a causa observada.

## Context Lock e evidências de entrada

- Repositório `KayzenRoot/goodz-acai`; base `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`, árvore `c5e23b6b9418dd60f9eb20999933e32595d98cc9`.
- Head auditado e head de entrada `476c15442c8ebc123ef436468dc34fa3c742ba24`, árvore `c13b835fa3ee37e68eea18f1a6cc5d1c3a46de95`, pai `ee39acb4505dee9dabbaa5e4e3a8979cd1827b21`.
- Revalidação antes da escrita: 52/52 blobs do Work Order original na base; 22/22 fingerprints suplementares do comentário 7295246460 em `814047b164d0574ef298efd0d04b6a404ffc3512`; e os nove fingerprints C1-CI-001 listados no comentário 7314619715, além do fingerprint do Work Order original (10 referências no total). Nenhuma divergência.
- A branch e a PR #10 apontavam ao head auditado; a PR estava aberta e em draft, a árvore de trabalho limpa. A allowlist tinha zero entradas e `public/` zero caminhos versionados.
- Preservar os 224 testes previamente registrados (114 Python, 101 Vitest e 9 Playwright) e a matriz 24/24; reexecutá-los no candidato. A evidência anterior da CI confirmou que o OTS ainda não foi executado porque o probe terminou `runner_isolation_probe_failed`.

## AUD-C1-CI-01 — atualização transitiva mínima

O advisory oficial [GHSA-ghv9-86vm-4v8m](https://github.com/advisories/GHSA-ghv9-86vm-4v8m), para CVE-2026-137199, foi consultado em 01/12/2026: versões `>=7.0.0 <7.1.0` estão afetadas e `7.1.0` é corrigida. A página atual classifica a vulnerabilidade como Critical (CVSS 9.2); o release upstream v7.1.0 descreve a correção para Windows e também documenta uma correção de escaping relacionada. Não inferir explorabilidade do site pelo rótulo do audit.

Metadados públicos do npm conferidos antes da implementação: `eslint@10.16.0` declara `cross-spawn: ^7.0.6`, que aceita `7.1.0`; `cross-spawn@7.1.0` declara Node `>=8`, licença MIT e dependências `which`, `path-key` e `shebang-command`, sem dependências de runtime novas em relação ao pacote resolvido. A integridade publicada é `sha512-/PHUIV1x/hZLpJN8KmyV2aYkT8pll4RjQ59TmhwkL/9B4HdOtlBQ2pos6iB2cfVRzpGHk3HXlRa8sdVYrPjIYw==`; tarball oficial: `https://registry.npmjs.org/cross-spawn/-/cross-spawn-7.1.0.tgz`. Confirmar novamente no lock e nas instalações congeladas. Registrar assinaturas/proveniência disponíveis; ausência de atestado não deve ser convertida em prova de origem do build.

Atualizar somente a resolução transitiva compatível para a menor versão corrigida (`7.1.0`). Preferir atualização dirigida do lockfile; usar override exato apenas se o pnpm não atualizar a dependência indireta de forma reprodutível e se a configuração mínima for aceita pelo Guard. Não atualizar ESLint nem outros pacotes. Confirmar `pnpm why/list` antes/depois, todos os paths resolvidos, diff do lock, hash de integridade, lifecycle scripts, licença, engines e audit atual. Executar instalação congelada sem scripts, lint e regressão nas plataformas que a execução autorizada disponibilizar. Não alterar threshold nem ignorar advisory.

## AUD-C1-CI-02 — diagnóstico e prova do isolamento

O registro anterior contém apenas o resultado agregado `runner_isolation_probe_failed`; portanto a causa permanece desconhecida até uma execução diagnóstica. Primeiro, adicionar telemetria bounded e sanitizada que distinga resultado esperado/observado, exit status real do filho, timeout, sinais/limites, marcadores controlados, stderr redigido e cleanup/reaping. Mapear os códigos de saída definidos no `PROBE_SCRIPT`; não tratar causa provável como fato.

Investigar de forma reproduzível, incluindo as hipóteses já registradas: descritor efêmero observado ao enumerar `/proc/self/fd`; estado e retorno JSON de `bwrap`; namespaces/barreira/PID/`/proc`; root e entrada read-only; scratch e permissões; `RLIMIT_CPU` soft/hard e o sinal real de término; descritores herdados; bloqueio de rede; `no_new_privs`, capabilities e seccomp; descendentes/timeout; limites de memória, CPU, wall e saída; e acesso do gerador de fixture ao checkout, home ou credenciais. Corrigir somente a causa comprovada, sem enfraquecer assertivas, limites, namespaces, seccomp, sandbox ou comportamento fail-closed. Testes negativos devem demonstrar que uma violação real de cada controle continua bloqueando a execução do OTS.

Se todos os controles objetivos passarem, o OTS real poderá executar no runner Linux autorizado com os hashes e fixtures sintéticas já fixados pelo adendo C1-CI-001. Se faltar qualquer prova, o OTS não será executado e CD03/CD04/CD05 permanecerão BLOCKED conforme aplicável. Logs devem ser limitados, sanitizados e nunca conter fonte, dados privados, credenciais ou diretórios internos.

## Caminhos autorizados

1. Este adendo, versionado em commit separado antes das correções.
2. `pnpm-lock.yaml` e, somente se indispensável à resolução dirigida, `package.json` ou configuração pnpm mínima.
3. `tests/ots_ci_preflight.py` e `tests/test_ots_ci_preflight.py`.
4. `.github/workflows/docs-quality.yml` apenas se indispensável para o diagnóstico ou correção, preservando steps obrigatórios, permissões, actions, execução sem soft-fail e a condição de que OTS só rode após os controles.

Sem alterações ao Work Order original, ao adendo C1-CI-001, `scripts/validate_source_pack.py`, `PUBLICATION_ALLOWLIST.json`, `public/`, aplicação, contratos, política de publicação, ledger, checkpoint, regras do repositório ou dependências não relacionadas. Separar commits da documentação, da atualização transitiva e do isolamento para rastreabilidade.

## Critérios de aceite

- **CD01:** Context Lock revalidado, este adendo commitado antes da implementação, paths/diff dentro do escopo, 224 testes e matriz 24/24 preservados, Guard e allowlist inalterados; PR #10 segue draft.
- **CD02:** advisory e faixa confirmados em fonte primária; compatibilidade de `7.1.0` com `eslint@10.16.0` provada; única resolução vulnerável corrigida; integridade, scripts, licença, engines e dependências verificados; auditoria sem HIGH/CRITICAL conhecido e sem exceções.
- **CD03:** causa exata do probe reproduzida e registrada; diagnóstico sanitizado distinto por condição; correção mínima; controles e limites positivos/negativos comprovados sem relaxamento; nenhuma chamada OTS antes de PASS.
- **CD04:** quando CD03 passar, execução Linux real do OTS fixado e corpus sintético C1-CI-001 concluídos no Actions com cleanup; se CD03 não passar, BLOCKED sem fallback.
- **CD05:** instalação congelada, regressões, 224+ testes, matriz 24/24, lint, typecheck, audit, peers/licenças, Guard, auditorias e dois builds limpos com manifestos idênticos na mesma plataforma/head; CI real do head final consultada. Windows não é homologado por evidência Linux.
- **CD06:** Evidence Bundle em português brasileiro com hashes/base/head/tree/commits, logs de runner/checkout, comandos e exit codes, fingerprints, paths/bytes/diff, negativos, causa comprovada vs. hipóteses, auditoria de dependências/licenças, manifesto de build, resultados CD01–CD06, riscos residuais e Checkpoint Delta PROPOSED. Não alegar PASS sem evidência.

## Entrega e parada

Fazer commits Conventional Commit claros, incluindo `WEB-IMP-004/C1-CI-002`, e push normal fast-forward na mesma branch. Atualizar o Evidence Bundle da PR #10 e confirmar o CI do head efetivo, mantendo a PR draft. Rollback somente com commit corretivo normal, sem reescrita de histórico. Parar após as evidências e aguardar auditoria independente. Sem merge, deploy, promoção de checkpoint, C2 ou WEB-IMP-005.
