# GOODZ AÇAÍ Digital — Source Pack v1.0 (APPROVED)

Discovery e Visual Lock permanecem registros históricos de planejamento e referência visual; não autorizam por si só implementação, importação de assets, deploy ou venda. Work Orders versionados controlam cada incremento, e cada autorização termina no escopo descrito pelo próprio Work Order. Consulte o [índice de Work Orders](work-orders/README.md). [Checkpoint empresarial](../00-project/CHECKPOINT.md) preservado como histórico.

## Índice e hierarquia

1. [Checkpoint](CHECKPOINT.md)
2. [Decisions Ledger](DECISIONS_LEDGER.md)
3. [Scope](SCOPE.md)
4. [Definition of Done](DEFINITION_OF_DONE.md)
5. [Architecture](ARCHITECTURE.md)
6. [Requirements](REQUIREMENTS.md)
7. [Project Overview](PROJECT_OVERVIEW.md), [Security](SECURITY.md), [Test/Benchmark Plan](TEST_BENCHMARK_PLAN.md), [Deployment](DEPLOYMENT.md), [Backlog](BACKLOG.md)
8. [Data Model](DATA_MODEL.md), [UI/UX](UI_UX.md), [Design System](DESIGN_SYSTEM.md), [SEO](SEO.md), [Integration Contracts](INTEGRATION_CONTRACTS.md), [Content Governance](CONTENT_GOVERNANCE.md)
9. [Work Order documental](WORK_ORDER.md), [Context Lock](CONTEXT_LOCK.md), [Work Orders de execução](work-orders/README.md)
10. [Audit Report e Evidence Bundle](AUDIT_REPORT.md), [Checkpoint Delta aprovado](CHECKPOINT_DELTA.md)

Direção de produto, stack, arquitetura estática, toolchain, Cloudflare Pages, Direct Upload e GOODZ Urban foram aprovados como decisões de planejamento. Work Orders versionados controlam cada incremento; uma ordem concluída não habilita a ordem seguinte nem qualquer mudança fora de seu escopo. Plano/domínio/Access permanecem pendentes de preflight. Git, evidências e decisões aprovadas prevalecem; registrar conflitos, não sobrescrever.

## Complemento visual

[Visual Lock v1.0](VISUAL_LOCK.md), [inventário de assets](VISUAL_ASSET_MANIFEST.md) e [Work Order documental](VISUAL_LOCK_WORK_ORDER.md). Digital Asset Pack v1.0 e escolha visual são referência visual; publicação de cada arquivo, licenças e allowlist dependem de autorização própria. Consulte a [política de publicação](PUBLICATION_POLICY.md) e a [allowlist](PUBLICATION_ALLOWLIST.json). Discovery histórico preservado; promoção de checkpoint depende do gate documentado.

## Governança digital

WEB-IMP-001: APPROVED, integrado e validado na PR #6; [registro de encerramento](https://github.com/KayzenRoot/goodz-acai/pull/6#issuecomment-7256327944), [Checkpoint](CHECKPOINT.md).

WEB-IMP-002: APPROVED, integrado e validado na PR #7; [registro de encerramento](https://github.com/KayzenRoot/goodz-acai/pull/7#issuecomment-7259951210). WEB-IMP-003: auditoria técnica APPROVED e aceite do proprietário registrado; [delta de fechamento](CHECKPOINT_DELTA-WEB-IMP-003.md). V03 foi efetivado pela integração protegida e validação da main. WEB-IMP-004 foi autorizado por Work Order versionado nesta branch; esta execução prepara apenas o shell PRE_LAUNCH, sem promover checkpoint. Auditoria independente e aceite visual continuam pendentes.

## WEB-IMP-002 — toolchain fixada

As versões abaixo foram consultadas no registry npm e nas fontes oficiais em 29/11/2026. Todas as dependências diretas estão fixadas sem intervalos; o lockfile é gerado por pnpm 12.23.0 e verificado com instalação congelada. Next.js 16.4.6, React 19.3.1 e React DOM 19.3.1 satisfazem os peers declarados. TypeScript 6.0.3 foi selecionado porque o typescript-eslint estável declara suporte até 6.1.0 exclusivo; TypeScript 7.0.2 excede essa faixa.

| Componente | Versão | Licença declarada | Compatibilidade e justificativa | Fonte |
|---|---:|---|---|---|
| Node.js | 24.22.3 | MIT | Linha LTS 24; patch atual e aceito por Next, Vite, Vitest, ESLint e Playwright | [release](https://nodejs.org/en/blog/release/v24.22.3/), [somas oficiais](https://nodejs.org/dist/v24.22.3/SHASUMS256.txt) |
| pnpm | 12.23.0 | MIT | Compatível com Node 24; binário oficial verificado por SHA-256 | [compatibilidade](https://pnpm.io/installation), [release](https://github.com/pnpm/pnpm/releases/tag/v12.23.0) |
| next | 16.4.6 | MIT | Node maior ou igual a 20.9.0; peers React e React DOM na linha 19; export estático documentado | [registry](https://www.npmjs.com/package/next/v/16.4.6), [export estático](https://nextjs.org/docs/app/guides/static-exports) |
| react | 19.3.1 | MIT | Satisfaz o peer do Next e o peer exato do React DOM fixado | [registry](https://www.npmjs.com/package/react/v/19.3.1) |
| react-dom | 19.3.1 | MIT | Peer React maior ou igual a 19.3.1 e abaixo da próxima major; versão alinhada | [registry](https://www.npmjs.com/package/react-dom/v/19.3.1) |
| zod | 4.6.7 | MIT | No bootstrap original validava metadados sintéticos; WEB-IMP-003 usa schemas estritos do domínio | [registry](https://www.npmjs.com/package/zod/v/4.6.7) |
| tailwindcss | 4.3.5 | MIT | Mesmo patch do plugin PostCSS oficial; CSS Variables demonstradas no shell técnico | [registry](https://www.npmjs.com/package/tailwindcss/v/4.3.5), [guia Next](https://tailwindcss.com/docs/installation/framework-guides/nextjs) |
| @tailwindcss/postcss | 4.3.5 | MIT | Plugin PostCSS da mesma versão do Tailwind CSS | [registry](https://www.npmjs.com/package/@tailwindcss/postcss/v/4.3.5) |
| postcss | 8.5.34 | MIT | Satisfaz a dependência declarada pelo plugin Tailwind fixado | [registry](https://www.npmjs.com/package/postcss/v/8.5.34) |
| typescript | 6.0.3 | Apache-2.0 | Dentro do suporte oficial maior ou igual a 4.8.4 e abaixo de 6.1.0 do typescript-eslint resolvido | [registry](https://www.npmjs.com/package/typescript/v/6.0.3), [compatibilidade](https://typescript-eslint.io/users/dependency-versions/) |
| @types/node | 24.19.4 | MIT | Tipos da linha Node 24 para o runtime fixado | [registry](https://www.npmjs.com/package/@types/node/v/24.19.4) |
| @types/react | 19.3.3 | MIT | Tipos React 19 compatíveis com React 19.3.1 | [registry](https://www.npmjs.com/package/@types/react/v/19.3.3) |
| @types/react-dom | 19.3.0 | MIT | Peer @types/react na linha 19.3, satisfeito pela versão fixada | [registry](https://www.npmjs.com/package/@types/react-dom/v/19.3.0) |
| eslint | 10.16.0 | MIT | Node 20.19+, 22.13+ ou 24+; configuração flat; compatibilidade TS via typescript-eslint e plugin oficial Next | [registry](https://www.npmjs.com/package/eslint/v/10.16.0), [config oficial](https://eslint.org/docs/latest/use/configure/configuration-files) |
| @next/eslint-plugin-next | 16.4.6 | MIT | Plugin oficial alinhado ao Next; regras recommended e core-web-vitals sem plugins auxiliares com peer incompatível | [registry](https://www.npmjs.com/package/@next/eslint-plugin-next/v/16.4.6), [regras oficiais](https://nextjs.org/docs/app/api-reference/config/eslint) |
| typescript-eslint | 8.74.0 | MIT | Peer ESLint 8/9/10; TypeScript maior ou igual a 4.8.4 e abaixo de 6.1.0 | [registry](https://www.npmjs.com/package/typescript-eslint/v/8.74.0), [compatibilidade](https://typescript-eslint.io/users/dependency-versions/) |
| vite | 8.4.0 | MIT | Node 20.19+ ou 22.12+; peer suportado por Vitest 5.1.2 | [registry](https://www.npmjs.com/package/vite/v/8.4.0) |
| vitest | 5.1.2 | MIT | Node 22.12+, 24 ou 26+; peers Vite 6.4, 7 ou 8 | [registry](https://www.npmjs.com/package/vitest/v/5.1.2), [requisitos](https://vitest.dev/guide/) |
| @playwright/test | 1.65.1 | Apache-2.0 | Node 20+; Chromium instalado explicitamente para os testes | [registry](https://www.npmjs.com/package/@playwright/test/v/1.65.1), [CI](https://playwright.dev/docs/ci) |

As licenças são declarações dos pacotes diretos no registry; o inventário transitivo vem de `pnpm licenses list --json`. O CI valida a estrutura real do JSON do pnpm, rejeita inventário vazio, grupos sem pacotes, categorias desconhecidas, licença ausente e divergência entre categoria e pacote. O resumo só registra contagens de licenças validadas; os campos `paths` e o JSON bruto não aparecem nos logs. A auditoria de vulnerabilidades cobre a árvore completa com `pnpm audit --audit-level=high`; vulnerabilidades moderadas são relatadas separadamente. Nenhum script de instalação de dependência fica habilitado: instalar com `--ignore-scripts` e executar somente lint, testes, build e instalação explícita do Chromium.

No inventário Windows x64 da execução, 207 entradas tinham licença declarada e nenhuma foi classificada como desconhecida: MIT (161), Apache-2.0 (20), Apache-2.0 AND LGPL-3.0-or-later (1), BlueOak-1.0.0 (3), CC-BY-4.0 (1), ISC (10), BSD-2-Clause (6), BSD-3-Clause (2), MPL-2.0 (2) e 0BSD (1). `@img/sharp-win32-x64@0.35.5` declara a combinação Apache/LGPL; `lightningcss` declara MPL. A árvore é usada como toolchain de build, mas as dependências e os chunks licenciados continuam sujeitos à revisão de distribuição antes de qualquer release. Não há deploy autorizado nesta ordem.

Hashes de distribuição usados: Node.js 24.22.3 Linux x64, 4f2b175a6d53a5c617a80dba2676238a0688cef28c6da4eba35c7d844e66fcfb; pnpm 12.23.0 Linux x64, b515e29f2ac1adc0fbe63173414a6682827baff24f17e7ad3476821bdef236ac. No preflight Windows x64, Node.js ZIP, e612af99f626ab415ea225af6bce5c971feb448cb5cae250bb1c3fa50c5f7d9f, e pnpm ZIP, 1a954bdc1b15ff036294279391d01a09407b7d46ff972a59d81f23becce96c1c, também foram conferidos.

## Uso local do bootstrap

O destino é exportação estática. O servidor de desenvolvimento existe apenas para implementação; testes E2E usam o HTTP estático local que serve out/ e retorna 404 HTTP sem fallback de SPA.

Com Node.js 24.22.3 e pnpm 12.23.0 no PATH:

1. pnpm install --frozen-lockfile --ignore-scripts
2. pnpm run lint
3. pnpm run typecheck
4. pnpm run test
5. pnpm audit --audit-level=high
6. pnpm licenses list --json
7. pnpm run build
8. pnpm run audit:export
9. pnpm exec playwright install chromium
10. pnpm run test:e2e

A comparação de duas instalações/construções limpas usa tests/rebuild_compare.py, exige SOURCE_COMMIT igual ao HEAD completo e árvore de trabalho limpa, além de dois caminhos de manifesto fora do repositório. O script remove somente node_modules, .next e out da raiz após confirmar os caminhos, reinstala com lockfile congelado e compara todos os caminhos, bytes e SHA-256. Os manifestos são evidência local e não são adicionados ao Git.

O workflow obrigatório mantém o job Source Pack integrity and publication guard, permissões contents: read, Actions fixadas por SHA e todas as regressões Python. Depois do guard, baixa Node e pnpm oficiais com hashes fixos, instala dependências sem lifecycle scripts, executa lint, typecheck, unit, audit, build, inspeção do export, E2E Chromium e a segunda instalação/build comparada. Não há cache de build, upload público de artefatos, secrets ou deploy.

O home contém somente conteúdo técnico em português, sem marca gráfica, produtos, catálogo, preços, canais, links externos, compra ou domínio. Metadados aplicam `noindex,nofollow`, sem canonical. O layout usa App Router, Tailwind CSS e CSS Variables, sem fontes remotas; um componente cliente mínimo controla somente o disclosure da navegação móvel, enquanto o restante do shell permanece server-side. O Next.js 16 gera HTML, chunks e payloads textuais RSC `.txt`, inclusive arquivos auxiliares da rota `_not-found`. O auditor fecha os caminhos, diretórios e tipos dessa árvore observada; admite somente os dois formatos confirmados para o payload da rota de erro — diretório `_not-found/__next._not-found/__PAGE__.txt` no build Windows ou arquivo `_not-found/__next._not-found.__PAGE__.txt` no build Linux — e rejeita uma mistura dos formatos. Aceita nomes de chunks somente por padrão restrito, exige que sejam referenciados pelo HTML, vincula os dois diretórios de Build ID a `SOURCE_COMMIT` e rejeita arquivos/diretórios extras, links simbólicos, reparse points e UTF-8 inválido. No HTML, permite somente elementos e atributos observados e destinos locais exportados; rejeita esquemas, `srcset`, estilos inline, refresh, canonical, formulários e interações não aprovadas. A única exceção interativa atual é o botão `type=button` do menu móvel: deve ter nome acessível, estado booleano e `aria-controls` apontando para uma `nav` com ID único e `hidden` coerente com `aria-expanded`. Diretivas robots duplicadas só passam quando todas são subconjuntos coerentes de `noindex,nofollow`, pois o Next gera `noindex` adicional nas páginas de erro. O conteúdo é confrontado com os padrões de credencial, dado privado e caminho local do Publication Guard. Em JavaScript gerado, atribuições simbólicas do runtime do Next causam falso positivo no padrão genérico do Guard; a auditoria usa as famílias específicas do Guard e procura valores literais em atribuições de nomes sensíveis. Essa análise é heurística e não substitui revisão manual do conteúdo e da rede antes de qualquer publicação. O `404.html` é servido com status HTTP 404 real no servidor local de teste.

O manifesto local lista caminho relativo, bytes e SHA-256 por arquivo. No CI, o comparador não imprime o conteúdo nem publica `out/`: registra o SHA efetivo de `HEAD`, plataforma e versões da toolchain, SHA-256 agregado de cada manifesto, número de arquivos e bytes exportados; compara os manifestos A/B na mesma plataforma. Windows local e Linux CI são evidências distintas, sem exigir igualdade entre plataformas.

## Governança e limites

WEB-IMP-002 não implementou catálogo, regras comerciais, Digital Asset Pack, serviços, backend, banco, domínio, deploy ou operação. WEB-IMP-003 implementou somente os módulos puros do domínio; a configuração real continua `PRE_LAUNCH`, sem produtos, canais, destinos ou assets, e `PUBLICATION_ALLOWLIST.json` permanece com `entries: []`. As fixtures `.invalid` existem apenas nos testes. WEB-IMP-004 acrescenta tokens e shell institucional textual sem importar assets, criar rotas comerciais ou alterar domínio, conteúdo de lançamento, guard ou allowlist. V04 não foi declarado: aceitação visual, licenças e revisão manual de acessibilidade permanecem pendentes. O checkpoint empresarial e o digital canônico não foram alterados; o delta desta execução é somente PROPOSTO.

O estado `ACTIVE` nos testes é uma simulação estrutural com evidência sintética. A consistência dos schemas, das referências ou dos hashes não autentica aprovação humana nem demonstra ownership, operação de marketplace, disponibilidade ou venda. Não existe checkout, My Way transacional, processamento de pedidos ou publicação comercial.

Consulte a [PR #7](https://github.com/KayzenRoot/goodz-acai/pull/7) apenas como registro histórico do WEB-IMP-002 e o [Checkpoint Delta de fechamento](CHECKPOINT_DELTA-WEB-IMP-002.md). A PR #7 não é o Evidence Bundle do WEB-IMP-003.

## WEB-IMP-003 — catálogo, política de lançamento e canais

O Work Order [WEB-IMP-003](work-orders/WEB-IMP-003.md) e as correções AUD-IMP003-01 a AUD-IMP003-06 foram executados exclusivamente na [PR #8](https://github.com/KayzenRoot/goodz-acai/pull/8), retirada de draft após auditoria e aceite do proprietário. A [Correction Delta 02](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7263026381) reconcilia o schema TypeScript ao manifesto canônico do Publication Guard e documenta a única exceção JSON de testes. O [Checkpoint Delta de fechamento](CHECKPOINT_DELTA-WEB-IMP-003.md) registra a base, o head auditado, as correções e os limites. O candidato estrutural não substituiu o aceite do SHA final nem a validação pós-merge; aquele Work Order não autorizou WEB-IMP-004 por si só.

`ReleaseCandidate` e `TrustedAuthorizationSnapshot` são entradas distintas. O snapshot de conteúdo compara o catálogo público completo de forma canônica e as homologações por SKU vinculam composição, alergênicos, assets e volume. O snapshot operacional exige gates versionados para identificação, conteúdo, fotos/licenças, volumes, alergênicos, condições comerciais, operação, delivery, atendimento, regularização, propriedade do canal, autorização do proprietário, aceite da release e smoke. A configuração real conserva os snapshots nulos, canais/destinos vazios e `entries: []`; não há aprovação ou operação comercial real neste Source Pack.

O preço não é modelado nos schemas e é rejeitado como campo desconhecido. Os volumes nominais individuais de 300, 500, 700 e 1000 ml são valores técnicos do contrato de validação sintética, não uma lista de SKUs homologados. Volumes, montagem e modelo de combos My Way/Together continuam pendentes de fonte e modelagem próprias. Referências, estruturas, estados ou serializações não autenticam aprovação humana. O contexto de lançamento é opaco para a API de ação e congelado em runtime; isso não é autenticação nem controle de acesso do host.

O Evidence Bundle atualizado, os resultados AC01–AC07 e as 24 combinações esperadas/observadas estão na PR #8. Os marcadores de catálogo consultados pelo auditor do export são compartilhados entre fixtures e scanner por `tests/export-fixture-markers.json`; fixtures de compatibilidade do manifesto são montadas em memória e validadas pelo guard Python. O scanner procura valores e classes parciais efetivamente usados pelas fixtures, sem afirmar detecção absoluta de todo dado privado.

No contrato de publicação, `metadata_review` e `authorization` são objetos `{ reference, sha256 }` com âncoras do ledger, não strings livres. O schema TypeScript é apenas estrutural; o guard Python continua verificando os bytes do asset, registros, hashes, path, tamanho, tipo e metadados. O arquivo `tests/export-fixture-markers.json` é a única exceção JSON versionada em `tests/`; a allowlist de assets segue vazia.

## WEB-IMP-004 — Design System Urban e shell institucional

O [Work Order WEB-IMP-004](work-orders/WEB-IMP-004.md) está versionado na branch `work/WEB-IMP-004`. A implementação técnica usa tokens CSS, componentes institucionais reutilizáveis e conteúdo PRE_LAUNCH sem dados comerciais. O auditor de export mantém a árvore e tipos fechados, e agora valida os elementos semânticos do shell, IDs únicos, destinos fragmentários existentes e referências `aria-labelledby` existentes; testes negativos cobrem âncoras ausentes ou ambíguas. A mudança no auditor toca a fronteira de publicação e foi reclassificada como ELEVATED para revisão independente.

O Digital Asset Pack e a referência foram verificados fora do repositório, mas não se tornam arquivos publicáveis por essa verificação. Logos, fotos, grafismos, ícones e fontes continuam omitidos; o fallback é `system-ui`. A diferença visual é substancial e requer comparação e aceite explícito. V04 permanece pendente, assim como avaliação manual por leitor de tela. Não há alteração na allowlist, Publication Guard, workflow, dependências ou lockfile. Esta ordem não autoriza WEB-IMP-005, deploy, merge ou promoção do checkpoint.
