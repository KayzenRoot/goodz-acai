# WEB-IMP-001 — Transição de governança, publication guard e CI

Status: AUTHORIZED FOR EXECUTION (ordem do proprietário para continuar após Visual Lock; somente este incremento). Risco ELEVATED. Executor: Codex. Auditoria separada antes de promover checkpoint ou merge.

## OBJECTIVE
Preparar o repositório público para receber software da GOODZ Digital em incrementos autorizados, sem enfraquecer a fronteira empresarial. Atender V01, WEB-R09/13 e AUD-WEB-01/VL-F03 no escopo deste incremento. Nenhuma aplicação nesta PR.

## CONTEXT / CONTEXT LOCK
Repo KayzenRoot/goodz-acai, branch work/WEB-IMP-001, base main 7a458a493a0e02afc91d0a4a4bf6a85fd17a2e71. PRs #4 (discovery) e #5 (visual lock) mescladas. Main base com check documental verde. Ruleset GOODZ-Main-Protection 28293520 ativo, sem bypass, squash, resolução de threads e check obrigatório Source Pack integrity and publication guard. Preservar. Não alterar configurações remotas. Não acessar o arquivo empresarial privado.
Fingerprints Git blob da base (não SHA-256):

| Fonte | Git blob |
|---|---|
| docs/website/CHECKPOINT.md | 826fc0eec4fbcf4f082e115245859e40d73e6881 |
| docs/website/DECISIONS_LEDGER.md | 3c5f6cdd7827c6749d2badd8fdb4fc5780f31db6 |
| docs/website/SCOPE.md | 8d07af898e432eed1a4a51cc3bc02073be3c5777 |
| docs/website/DEFINITION_OF_DONE.md | af9be6cd5bff3c95fb08c5b4663e13f6a7b88244 |
| docs/website/ARCHITECTURE.md | 824c8debfeb1f97c4874a15643491ea3349285bd |
| docs/website/REQUIREMENTS.md | 507cd6b575dd0ca34425f7497c0eb6db94686e91 |
| docs/website/BACKLOG.md | 4a5f88795bc77cbbad32c8338653c71b0c95597d |
| docs/website/SECURITY.md | e4557f6037ef4cef49bd56ab770c8a305228c03c |
| docs/website/VISUAL_ASSET_MANIFEST.md | 4b81caab04a729c67b9be5695dd6c652a8459690 |
| docs/website/TEST_BENCHMARK_PLAN.md | b54c64bf8308d40117392cb81bff72c3e23a7722 |
| AGENTS.md | 323818d1225af6096a20dbb3e44c1f8ef764fa60 |
| scripts/validate_source_pack.py | 0dc4013363c04a76a1d21ed3e983f541b9bbc23e |
| .github/workflows/docs-quality.yml | f89f9d19488e9522c5dfa68b916c3979e98e62f2 |
| docs/10-audit/PUBLIC_PRIVATE_BOUNDARY.md | 6b6d92f9cf2497477c50f95e56d0d4df23f79dc0 |

## FILES / SOURCES TO READ
Ordem: checkpoint digital, ledger, Scope, DoD, Architecture, Requirements, Security, Backlog, Test Plan, Visual Lock/manifesto. Leia AGENTS, README, SECURITY, CONTRIBUTING, .gitignore, assets/README, template de PR, guard, workflow e fontes históricas de preservação. Preserve sua história e regras empresariais. O escopo histórico não veta o novo Work Order explicitamente autorizado.

## PREFLIGHT
Confirme repo público correto, acesso Git, worktree limpo (não apagar trabalho alheio), branch, base, fingerprints e PR deste ID. Reutilize branch/PR preparadas, não crie duplicata. Execute baseline antes de editar: python scripts/validate_source_pack.py; python -m py_compile scripts/validate_source_pack.py; git diff --check. Registre estado real do CI/ruleset e versões. Se main ou fonte crítica mudar externamente, STALE: parar e relatar, sem rebase destrutivo. Se baseline falhar, diagnosticar; corrigir apenas se dentro do escopo e com evidência.

## SCOPE / REQUIREMENTS
1. Reconciliar AGENTS, README, SECURITY, CONTRIBUTING, assets/README e template de PR na medida necessária: distinguir preservação histórica, discovery/visual aprovados e escopo técnico por Work Order. Manter fonte de verdade digital/empresarial, aprovação explícita antes de merge, proibição de originais e segredos. Esclarecer que CI posterior ao push não torna seguro enviar dados restritos; revisão local antes de stage/commit/push é obrigatória. Sem reescrever histórico.
2. Adaptar guard Python existente (preferir stdlib, sem dependência nova desnecessária). Preservar todos os controles existentes de arquivos requeridos, links locais, hashes históricos, padrões de segredo e caminhos locais, com testes de regressão. Incluir todos os documentos digitais aprovados, este WO e política/manifesto de publicação quando criados. Substituir o check textual de README exclusivo de preservação por verificação de escopo atual/histórico equivalente, não suprimir a proteção.
3. Definir política explícita de caminhos/tipos para software futuro (src, tests, arquivos de configuração conhecidos e public com allowlist); desconhecido falha fechado. Texto UTF-8 e sem dados privados; não aceitar conteúdo arbitrário só por extensão. Separar gerados/caches não versionados de conteúdo Git; verificar árvore/index candidato de maneira determinística, incluindo arquivos novos destinados ao commit. Não ignorar arquivos rastreados por estarem em .gitignore. Definir .gitignore mínimo para Node/Next/pnpm e Python sem ocultar lockfile ou assets aprovados. Rejeitar links simbólicos, submodules/gitlinks e caminhos ambíguos/inseguros em escopo público; tratar erros de leitura/decodificação e metadados fail-closed.
4. Preparar manifesto de allowlist versionado, **inicialmente vazio**. Cada futura entrada exige caminho exato, tipo real, tamanho, SHA-256, origem, licença, revisão de metadados, finalidade e referência verificável de autorização. Rejeitar entradas duplicadas, desconhecidas, incompletas, órfãs, alteração de bytes, tipo disfarçado e arquivos fora do caminho permitido; proibir archives, planilhas, documentos comerciais, fontes originais, segredos e conteúdo privado mesmo com entrada. Não autorizar formatos apenas pela extensão/hash: implementar verificações reais adequadas aos formatos que declarar suportados; SVG deve rejeitar execução, referências externas e elementos/atributos perigosos. Se formato/metadata não puder ser validado de forma segura, manter bloqueado e declarar gate futuro. Nunca importar o Digital Asset Pack, suas pranchas, referência JPEG ou fontes reais neste WO. Fixtures sintéticas somente em temporários locais/testes, não binários no Git. Não aceitar fixture como asset público.
5. CI: manter workflow .github/workflows/docs-quality.yml, nome do job obrigatório, eventos PR/push main e permissions contents: read; manter Actions fixadas por SHA. Executar guard e testes automatizados em Python 3.12; verificar syntax e diff whitespace; checkout sem credenciais persistentes se compatível. Sem pull_request_target com execução de código não confiável, sem acesso privado, token de deploy ou novos segredos. Testar também a cobertura dos novos commits candidatos antes do push: revisão dos arquivos/bytes e diff em cada commit a enviar, para não aceitar arquivo sensível adicionado e removido no mesmo PR. Documentar limites da análise (heurística, ausência de pre-receive e proteção contra autoalteração do guard depende de revisão). Não alegar prevenção absoluta.
6. Documentar política, comandos reproduzíveis, teste e limites. Atualizar fontes operacionais afetadas de maneira mínima e propor Checkpoint Delta separado; não declarar V01 ou checkpoint APPROVED antes da auditoria.

## OUT OF SCOPE
Next.js, npm/pnpm install do app, package.json de aplicação, página, componente, fonte, imagem real, dados comerciais, importação de assets, catálogo, API, backend, banco, checkout, Cloudflare, contratação, DNS, deploy, publicação ou mudança de visibilidade. WEB-IMP-002 e seguintes proibidos. Não mexer no repo privado. Não alterar ruleset, branch protection ou secrets. Não remover fontes históricas.

## ARCHITECTURE RULES / CONSTRAINTS
Fail-closed, privilégio mínimo, análise determinística, sem complexidade ou serviços antecipados. Preservar decisões e hashes de originais. Scan sem imprimir valores sensíveis nem conteúdo de arquivos rejeitados; emitir caminho sanitizado e classe de erro. Não confiar em manifesto autocertificado como autorização comercial. Alterações do próprio guard, política e allowlist exigem revisão do diff e aprovação independente do executor. Nunca contornar bloqueio usando base64, arquivos renomeados ou paths alternativos. Nenhum push de fixture negativa ou segredo sintético que dispare scanners; construir padrões de teste em runtime e temporários.

## ACCEPTANCE CRITERIA / PROOF OBLIGATIONS
- AC01: baseline e lock reproduzidos; escopo histórico preservado e governança atual coerente.
- AC02: guard aceita árvore limpa da fase e amostras sintéticas de software permitido, rejeita caminho/tipo desconhecido e arquivo tracked em diretório ignorado.
- AC03: allowlist vazia; qualquer asset real bloqueado; teste isolado de entrada sintética válida para cada formato suportado, e negativos para hash/tamanho/tipo/path/metadata/autorizações, órfãs/duplicatas, SVG perigoso e extensão dupla/disfarce. Formatos não suportados rejeitados explicitamente.
- AC04: bloqueio de originais, arquivos de ambiente, credenciais, bytes não UTF-8 não autorizados, links quebrados/escape, symlinks/gitlinks e falha de leitura; regressão dos checks anteriores.
- AC05: arquivos não rastreados de cache/build não causam falso positivo, mas arquivo rastreado no mesmo caminho é rejeitado quando proibido; arquivos staged novos avaliados. Verificar histórico novo, inclusive inclusão e remoção intermediária.
- AC06: workflow obrigatório preservado, testes efetivamente rodados em CI com permissões mínimas, check final verde no head real. Sem configuração remota enfraquecida.
- AC07: diff limitado ao WO, nenhum asset/binário comercial, código de aplicação ou dado privado; zero HIGH/CRITICAL conhecido. Evidência e limitações, rollback por revert em PR (não reescrever Git). Gate V01 candidato, não autoaprovado.

## TESTS
Use unittest ou ferramenta Python já disponível, testes em diretórios temporários e repositórios Git sintéticos. Cubra cada AC com positivos e negativos, inclusive caso de guard inválido que deve sair com status não zero. Teste o fluxo Git de arquivo adicionado/removido em commits sucessivos. Execute baseline final, suíte completa, py_compile, git diff --check, scan dos commits candidatos e inspeção de diff. Verifique workflow YAML/semântica e job CI real. Lint/typecheck/build do app N/A: aplicação inexistente neste WO; não inventar PASS. Se CI não acessível ou check obrigatório ausente, BLOCKED.

## DELIVERABLES / REVIEW FORMAT
Implementação mínima, testes, política/allowlist vazia, docs reconciliados, Evidence Bundle e Checkpoint Delta proposto. Commit e push somente após revisão local; atualizar a mesma PR, com ID estável. Relatório PT-BR: base/head, context lock, lista de arquivos, decisões, AC01–07 PASS/FAIL/BLOCKED e evidência individual, comandos/exit codes, CI run/link, diff e scan, riscos/limites, erros corrigidos, plano de revert, delta proposto. Sem dados privados em evidências. Não declarar auditoria independente pelo próprio executor.

## STOP CONDITION
Parar após PR atualizada e evidências. Não mesclar, não promover checkpoint, não iniciar WEB-IMP-002. Se falha segura dentro do escopo, corrigir na mesma branch; se HIGH/CRITICAL conhecido ou falta de evidência, CORRECTION REQUIRED/BLOCKED. Aguardar auditoria e autorização explícita do proprietário.
