# Checkpoint Delta — WEB-IMP-004 (proposto)

Promotion status: PROPOSED
Previous checkpoint SHA-256: 3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7
Candidate checkpoint SHA-256: 3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7
Work Order: docs/website/work-orders/WEB-IMP-004.md

Base autorizada: `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`; árvore `c5e23b6b9418dd60f9eb20999933e32595d98cc9`. Branch: `work/WEB-IMP-004`. O Work Order íntegro tem 23.091 bytes e SHA-256 `645bbaddfd76676a393973ad62643bab45f8e924c67f3abbafadee7986b338a3`; foi o primeiro commit da branch. Context Lock revalidado: 52/52 fingerprints. Os bytes do checkpoint digital permanecem idênticos à base; este delta não o promove.

## Escopo técnico proposto

- Definir os tokens oficiais em `src/styles/tokens.css` e integrar CSS Variables ao tema Tailwind, usando `system-ui` local enquanto licença e arquivo web da família Lato não forem confirmados.
- Implementar header, navegação por âncoras locais, link de salto, Home PRE_LAUNCH não comercial, footer e 404 HTTP em componentes server-side reutilizáveis.
- Atualizar o auditor do export somente para os elementos semânticos necessários e para verificar fragmentos existentes, IDs únicos e referências `aria-labelledby` existentes; manter árvore/tipos fechados, destinos estritos, varredura de conteúdo, markers e Publication Guard.
- Documentar omissões, fallback, contraste, regressões e limites. Preservar V01–V03, `bootstrapStatus`, domínio, contratos, `PUBLICATION_ALLOWLIST.json` vazia, workflow, dependências e lockfile.

## Critérios e estados

## Evidência final observada

PR draft: [#10 — WEB-IMP-004](https://github.com/KayzenRoot/goodz-acai/pull/10). A proveniência do head final, do checkout efetivo de CI, dos checks e dos manifestos está no Evidence Bundle da PR.

- Context Lock: 52/52 fingerprints; Work Order íntegro e versionado antes do código.
- Testes locais no head: 81 Python, 99 Vitest e 5 Playwright; matriz de lançamento 24/24; lint, typecheck, export, dependências, licenças e Publication Guard aprovados.
- Builds locais Windows/Node 24.22.3/pnpm 12.23.0: A/B idênticos, manifesto SHA-256 `92fde5e439f354a0fd103acf64389bdabb6728bf5ffcdc38f32122c42fa67820`, 23 arquivos, 657.571 bytes.
- CI remoto do head final: PASS; run, SHA efetivo de build e resultados completos estão registrados no Evidence Bundle da PR. Builds A/B idênticos dentro de cada plataforma; os hashes Windows e Ubuntu diferem, portanto não se afirma reprodutibilidade entre plataformas.
- Capturas locais: 20 screenshots, cinco viewports, página inteira, duas seções e 404, registradas no Evidence Bundle. Imagens ficaram fora do repositório e da PR.

## Critérios e estados

- AC01 — PASS: Context Lock, proveniência da base, baseline de 178 testes e Work Order versionado antes do código.
- AC02 — PASS: tokens oficiais, contrastes medidos para combinações usadas, fallback de fonte documentado e componentes reutilizáveis sem dependências novas.
- AC03 — BLOCKED para revisão manual com leitor de tela. Playwright verificou semântica, skip link, teclado, foco, reflow nos cinco viewports e movimento reduzido.
- AC04 — PASS: PRE_LAUNCH fail-closed, sem comércio, fixtures ou assets no export, metadados noindex/nofollow, destinos locais, HTTP 404 real e matriz 24/24.
- AC05 — BLOCKED: comparação documentada; V04 aguarda liberação de publicação/licenças dos assets usados e aceite visual explícito do proprietário.
- AC06 — PASS: checks locais e CI remoto verdes; dois manifestos A/B idênticos dentro de cada plataforma; auditoria de dependências/licenças, histórico e Publication Guard aprovados.
- AC07 — PASS para encerramento do executor: PR draft #10 aberta, delta PROPOSED e nenhum merge, deploy, promoção ou WEB-IMP-005. Auditoria independente, aceite visual e revisão manual continuam pendentes.

## Bloqueios e riscos residuais

1. V04 depende de licença e autorização para cada asset exibido, comparação do render e aceite explícito do proprietário. O shell implementado é tipográfico e diverge substancialmente da referência, inclusive no menu móvel.
2. Revisão manual com leitor de tela e zoom real não são substituídos por Playwright, cálculos de contraste ou testes automatizados.
3. A extensão do auditor de export toca a fronteira de publicação. Risco reclassificado como ELEVATED; requer revisão independente reforçada. A análise permanece heurística e a allowlist continua vazia.
4. V05–V09, hospedagem, deploy, operação, conteúdo comercial e publicação seguem fora desta execução.

## Rollback

Não houve merge. Se ocorrer eventual squash merge autorizado após auditoria e aceite explícito, confirme o `merge_commit_sha` efetivo em `main` e abra um novo PR de revert usando esse SHA. O head da branch não substitui o SHA criado pelo squash merge. Não reescreva histórico nem use force-push.
