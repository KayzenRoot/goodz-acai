# WEB-IMP-004 / C1-CI-001 — preflight isolado do OTS no CI

**Estado:** adendo autorizado, versionado antes da implementação.
**Risco:** ELEVATED.
**Fonte de autorização:** [comentário do proprietário na PR #10](https://github.com/KayzenRoot/goodz-acai/pull/10#issuecomment-7308342679).

## Objetivo e limites

Provar, no runner Linux x86_64 do GitHub Actions, a aquisição, integridade, isolamento e execução real do OpenType Sanitizer (OTS) 9.3.0 usando apenas fixtures sintéticas. O harness é experimental e serve à investigação C1; não valida política de publicação, não é usado em runtime e não aprova uso ou distribuição de fontes.

Somente estes caminhos podem mudar nesta ordem:

1. `docs/website/work-orders/WEB-IMP-004-C1-CI-001.md` — este adendo, preservando o Work Order original.
2. `tests/ots_ci_preflight.py` e, se necessário, `tests/test_ots_ci_preflight.py`; helpers adicionais apenas dentro de `tests/` e explicitados antes de uso.
3. `.github/workflows/docs-quality.yml`, por um único step mínimo ao final do job obrigatório existente `Source Pack integrity and publication guard`.

É proibido alterar `src/`, Publication Guard, allowlists, contratos, ledger, checkpoint, lockfile, `package.json` e `public/`, ou adicionar binários, fixtures, fontes, assets, dependências do projeto, workflow/job ou infraestrutura. A allowlist permanece vazia. Não mudar triggers, nome do check, runner, permissões `contents: read`, actions pinadas, `persist-credentials: false`, steps existentes ou transition gate. O novo step roda somente em eventos de PR/revisão da PR #10; não pode ser ignorado nessa PR, usar `continue-on-error`, produzir sucesso sem executar a prova ou tornar verde um job com falha anterior. Sem `pull_request_target`, secrets, credenciais, cache, upload de artifacts, self-hosted, instalação privilegiada, alteração de imagem, ruleset ou desativação de segurança do host.

## Context Lock e baseline

- Repositório `KayzenRoot/goodz-acai`, branch `work/WEB-IMP-004`, PR #10 mantida OPEN/DRAFT.
- Base: `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`; tree `c5e23b6b9418dd60f9eb20999933e32595d98cc9`.
- Head autorizado para execução: `814047b164d0574ef298efd0d04b6a404ffc3512`; tree `44173d6c18352c4a59295d0a6c556b145f558217`.
- Work Order original `docs/website/work-orders/WEB-IMP-004.md`: SHA-256 `645bbaddfd76676a393973ad62643bab45f8e924c67f3abbafadee7986b338a3`.
- Context Lock: 52/52 fingerprints do Work Order original e 22/22 do suplemento C1 revalidados sem divergência; allowlist e `public/` vazios.
- A baseline do head contém 82 testes Python, 101 Vitest e 9 Playwright (192), e matriz de lançamento/canais 24/24. Reexecutar e preservar.
- Antes de cada escrita, revalidar PR/base/head/tree, branch, estado limpo, allowlist e fingerprints. Divergência não auditada implica STOP.

## Toolchain de auditoria fixada

OTS v9.3.0 será adquirido apenas durante o workflow, por HTTPS com redirects HTTPS, timeout e teto de tamanho. Validar o arquivo antes de abrir:

| Artefato | Tamanho exato | SHA-256 |
|---|---:|---|
| Linux x86_64 release ZIP | 3.803.247 bytes | `1caab4037806688203efd124b97443694794ca69a3dddd9a42b4833a4f8c4967` |
| Linux x86_64 `ots-sanitize` | 973.272 bytes | `cab3c8d1b83a1745cb38672a899474411e4aaa98bad6f4ac6066a20a42622457` |
| Linux x86_64 `ots-idempotent` (não precisa ser executado) | 2.025.944 bytes | `ae1e5c891ad3d344a3541db84a7eb673b141c7e827dedc538d0486ca49a06094` |

O arquivo ZIP deve conter somente caminhos/tipos esperados, sem traversal, links, duplicatas, colisões, arquivos especiais ou expansão excessiva. Extrair apenas `ots-sanitize`; conferir tamanho, hash, arquitetura e versão. Hash ou tamanho divergente significa que o binário não pode ser executado. Usar caminho absoluto verificado; nunca alterar `PATH` ou `GITHUB_PATH`. Temporários ficam sob diretório exclusivo de `RUNNER_TEMP` e são removidos inclusive em falha.

Para criar a fixture WOFF2 positiva, usar somente em temporário, sem dependência de projeto ou instalação global:

| Auxiliar | Origem e versão | Licença | Artefato Linux/Python 3.12 | SHA-256 |
|---|---|---|---|---|
| fontTools | PyPI, `fonttools==4.60.1` | MIT | `fonttools-4.60.1-py3-none-any.whl`, 1.143.175 bytes | `906306ac7afe2156fcf0042173d6ebbb05416af70f6b370967b47f8f00103bbb` |
| Brotli Python | PyPI, `Brotli==1.1.0` | MIT | `Brotli-1.1.0-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl`, 2.919.252 bytes | `d0c5516f0aed654134a2fc936325cc2e642f8a0e096d075209672eb321cff408` |

Obter os wheels por URL fixada em `files.pythonhosted.org`, validar seus hashes antes de instalar em diretório temporário isolado e conferir os metadados de licença contidos nos wheels. Sem alternativa por download não verificado, resolução dinâmica, pacote de projeto ou instalação global. O helper não pode receber fonte real nem acessar rede durante geração/parsing.

## Isolamento e limites obrigatórios

Inspecionar e registrar imagem/versão do runner, kernel, arquitetura, disponibilidade e versão de `bwrap`/`prlimit`, user namespaces e capacidades efetivas. Ausência de qualquer requisito é FAIL/BLOCKED. Não usar `sudo`, não relaxar AppArmor/seccomp/segurança e não executar OTS fora da sandbox.

Executar como usuário não privilegiado. A sandbox deve usar namespaces de usuário, PID e rede; sem rede, capabilities ou novos privilégios; ambiente sanitizado; sem FDs herdados além de stdin/stdout/stderr, credenciais, checkout, home, sockets ou outros diretórios do runner. Montar somente `ots-sanitize` verificado, bibliotecas de runtime necessárias em read-only, fixture sintética read-only, `/proc` isolado, `/dev` mínimo e scratch próprio com escrita limitada. Um probe controlado dentro da sandbox deve confirmar: conexão a `1.1.1.1:443` bloqueada, entrada não gravável, checkout/home/credenciais inacessíveis, scratch gravável dentro da cota e ausência de handles herdados.

Limites por execução: memória 128 MiB, CPU 5 s, wall 8 s, WOFF2 de entrada até 57.344 bytes, SFNT decodificado até 188.416 bytes, saída OTS até 192.512 bytes, até 20 tabelas e 520 glifos. O tamanho anunciado no cabeçalho não comprova o tamanho decodificado. Relatar separadamente o escopo de cada limite. Limite de processo isolado não prova agregado: impedir criação de descendentes por política verificável e demonstrar que timeout encerra todo o grupo/namespace; se isso ou qualquer limite não puder ser medido, BLOCKED. Não exaurir recursos do runner.

## Fixtures e ensaios

Gerar deterministicamente, em diretório temporário, uma fonte sintética mínima válida e comprimi-la para WOFF2. Nenhuma fonte real, dado GOODZ, fixture versionada, base64 ou bytes de fonte no log. Executar o gerador em ambiente temporário e bounded. OTS real deve aceitar a fixture positiva e rejeitar fixtures sintéticas mínimas de magic incorreto, truncamento, byte trailing e estrutura inválida. Conferir código de saída e arquivo de saída; falha não pode deixar artefato aceito. Cobrir timeout, executável ausente/falho, arquivo compactado inseguro, digest/tamanho incorreto do archive e do executável; nos casos de integridade o OTS não pode ser iniciado. Log limitado e sanitizado.

Os testes unitários do harness não podem acessar rede nem baixar/executar OTS. A política de reparos, tabelas e validação semântica continua fora desta ordem e não pode ser declarada concluída.

## Critérios de aceitação

- **CI01:** lock validado, adendo versionado antes do código, diff dentro dos caminhos autorizados, baseline 192 e matriz 24/24 preservadas, allowlist vazia e Guard/contratos inalterados.
- **CI02:** aquisição real na Actions; tamanho/hash de archive e executável, versão/arquitetura e extração segura verificados; negativos de integridade provam não execução.
- **CI03:** probe no runner comprova isolamento, controles de descendentes e os limites mensuráveis. Runner incompatível resulta em BLOCKED sem fallback.
- **CI04:** OTS real executa as fixtures positivas/negativas listadas; timeout, ausência, falha e ausência de output aceito são testados.
- **CI05:** o step roda e passa na PR #10 no head final; logs comprovam SHA efetivo, runner, hashes, comandos/casos/limites e exits. Nenhum skip ou sucesso simulado. Windows não é homologado por execução Linux; preservar apenas evidências AppContainer/Job existentes e indicar limitações.
- **CI06:** revisão de paths/bytes/diff/histórico, lint, typecheck, 82+ testes Python, 101 Vitest, 9 E2E, build, auditoria de exportação, audit/peers/licenças e demais checks existentes; dois builds limpos no mesmo SHA/plataforma com manifestos idênticos. Registrar falhas herdadas sem as ocultar. PR segue draft; Checkpoint Delta apenas PROPOSED.

## Preflight local capturado antes da implementação

No head autorizado, em 2026-12-01: `python scripts/validate_source_pack.py`, 82 testes Python, `py_compile`, lint, typecheck, 101 Vitest, build, auditoria do export fechado e 9 Playwright passaram. A inspeção remota anterior registrou matriz 24/24. `pnpm audit --audit-level=high` retornou exit 1 por `cross-spawn@7.0.6` transitivo de ESLint, GHSA-ghv9-86vm-4v8m (severidade crítica; correção publicada a partir de 7.1.0); `pnpm peers check` passou. A ordem proíbe alterar dependências/lockfile, portanto esta falha herdada deve permanecer explícita e não pode ser ocultada por mudança de threshold ou soft fail.

## Entrega e parada

Revisar bytes e paths antes do stage; validar o Source Pack, testes, sintaxe e `git diff --check`. Versionar este adendo primeiro. Só então implementar o harness e o step autorizado, corrigir defeitos próprios e reexecutar checks. Fazer commit Conventional Commit com `WEB-IMP-004/C1-CI-001`, push fast-forward na mesma branch e atualizar a PR #10 ainda draft. Consultar o CI real do head final. Evidência em português brasileiro deve classificar CI01–CI06 como PASS/FAIL/BLOCKED e registrar base/head/tree, commands/exits, logs, hashes, proveniência, controles e riscos sem paths privados.

Parar após evidências e CI do candidato, mesmo se BLOCKED. Sem C2, alteração de contrato/Guard/allowlist/checkpoint, publicação de assets/fontes, retirada de draft, merge, deploy ou início de WEB-IMP-005. Rollback apenas por commit corretivo no mesmo PR, sem reescrever histórico.
