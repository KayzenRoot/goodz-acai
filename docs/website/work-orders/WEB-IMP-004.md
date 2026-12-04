# WEB-IMP-004 — Design System Urban e shell institucional

Estado: AUTHORIZED FOR PREFLIGHT AND SCOPED EXECUTION, conforme autorização do proprietário de iniciar WEB-IMP-004 após fechamento da PR #8. Preparação documental em 29/11/2026. Risco inicial STANDARD; ELEVATED se houver mudança de guard, auditor de segurança ou fronteira de publicação. Esta ordem não autoriza nenhum asset novo, publicação, comercialização, deploy ou alteração administrativa. Executor Codex; auditoria independente e aceite explícito do proprietário no head efetivo. O gate visual permanece obrigatório, sem dispensas implícitas.

## OBJECTIVE
Construir fundação reutilizável GOODZ Urban (tokens oficiais, componentes, layout responsivo, navegação institucional, home não comercial e 404), mantendo a fronteira fail-closed de WEB-IMP-003. Atender WEB-R01/07/21/23 no escopo do incremento e preparar V04; não declarar V04 final nem fidelidade integral enquanto faltarem assets/licenças e aceite visual. Preservar V01–V03, WEB-R02/06/09/10/12/13/17/18/19. WEB-IMP-005 implementará catálogo, detalhes, canais e SEO; WEB-IMP-006 concluirá regressão integrada/qualidade.

## CONTEXT / CONTEXT LOCK
Repo público KayzenRoot/goodz-acai; branch proposta work/WEB-IMP-004, inexistente na consulta inicial; PR nova em draft. Base imutável main `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`, árvore `c5e23b6b9418dd60f9eb20999933e32595d98cc9`. WEB-IMP-003 APPROVED/MERGED/VALIDATED, PR #8, CI main 46319253201 success, 178 testes; [fechamento](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7263902208). Ruleset GOODZ-Main-Protection 28293520 ativo sem bypass; squash e check obrigatório Source Pack integrity and publication guard. Nenhuma PR aberta na consulta inicial. As fontes históricas ainda condicionam V03 ao registro de integração, agora satisfeito pela evidência acima; não reescrever decisões. Os fingerprints abaixo são Git blobs da base, não SHA-256. Revalidar cada linha por `git rev-parse BASE:path` e a árvore por `git rev-parse BASE^{tree}` antes de qualquer alteração; conferir main remota. Não substituir a base por HEAD de execução.

| Fonte | Git blob |
|---|---|
| docs/website/CHECKPOINT.md | cab5079eba5538a0404b04ddced91490f554e7b2 |
| docs/website/DECISIONS_LEDGER.md | 0eb248756e35cd5e84b036fd57a1ef8fa1db5a38 |
| docs/website/SCOPE.md | 8d07af898e432eed1a4a51cc3bc02073be3c5777 |
| docs/website/DEFINITION_OF_DONE.md | 9a5bdebc618409ac8fb8231ac2c22ad76c8e6a40 |
| docs/website/ARCHITECTURE.md | 824c8debfeb1f97c4874a15643491ea3349285bd |
| docs/website/REQUIREMENTS.md | 507cd6b575dd0ca34425f7497c0eb6db94686e91 |
| docs/website/BACKLOG.md | 80bedae83b94d401836eb60c433650aacdf0f01c |
| docs/website/README.md | a72fd06669288b22b8e3adc47d888802820dd28f |
| docs/website/DESIGN_SYSTEM.md | 73e8f66975aecdd307222d1a4f48e5f1c33172c3 |
| docs/website/UI_UX.md | 91f0b1d54ccc0ce4ca3bab6630b6b1dcdd57eeb8 |
| docs/website/VISUAL_LOCK.md | a65e19d6111221a4a6315764be07c89c450729be |
| docs/website/VISUAL_ASSET_MANIFEST.md | 4b81caab04a729c67b9be5695dd6c652a8459690 |
| docs/website/VISUAL_LOCK_AUDIT.md | 4ea37aeb73d4bfb56f38023df87e5db7813c786b |
| docs/website/CONTENT_GOVERNANCE.md | 6d922e860242ae94a82f01fe9ca694b13911b999 |
| docs/website/SECURITY.md | 17e1de5cdb401bc908f10c71517c8851caa240e3 |
| docs/website/TEST_BENCHMARK_PLAN.md | b54c64bf8308d40117392cb81bff72c3e23a7722 |
| docs/website/PUBLICATION_POLICY.md | 14e78f2c140ce5f07c21efb0b7362dd72f90ce7a |
| docs/website/PUBLICATION_ALLOWLIST.json | 7f19696e7be79af4fbab91db7075dbcfa734f62e |
| docs/website/DATA_MODEL.md | 15379a41cb0c4e331d5ef3ee4df9011342943ed0 |
| docs/website/INTEGRATION_CONTRACTS.md | 70aa0c75221a82edc3b293d0caba165e157a9a4b |
| docs/website/CHECKPOINT_DELTA-WEB-IMP-003.md | c0b59866bf2debd478f4a03f9cadb02702a32d24 |
| docs/website/work-orders/README.md | 5556849fecb027fc955d6ccab35ccefd381d784a |
| docs/website/work-orders/WEB-IMP-003.md | 33a5bd54bc40152ce2ea3bbbe79b8b7cb5958e20 |
| docs/00-project/CHECKPOINT.md | bbfb2ac82e8f92afa540806b57fd8334b6c6ca8c |
| docs/09-governance/DECISIONS_LEDGER.md | d91918fed69feb4253459f8f9bd5e4f36025dfaa |
| docs/01-brand/BRAND_GUIDELINES.md | 9977bcafc19606a9d407d6743dff9be1a73a1396 |
| AGENTS.md | 9e86139c54b8337b7d217875fb0751e204df028f |
| package.json | adc01a17b5df2a6b513e5dec705130fb769d13f5 |
| pnpm-lock.yaml | 213ec1fe962aa2dc6e52b6e4ff9de73d9bd78235 |
| next.config.ts | 7417af3d4523548c594922893dc637c73511c240 |
| tsconfig.json | 73c594e0082e879b01a8c087bdb0ecc0baf4a27e |
| playwright.config.ts | ef4028e345454689923583146603d1135daa4fa7 |
| vitest.config.ts | 21e1e15063f99a7dd84851f63a2429a60b807dbb |
| .github/workflows/docs-quality.yml | 3f3906606c344c50c9fcf05f287485331cd48ac4 |
| scripts/validate_source_pack.py | 93949b4580b1b6dccfffb250ad62a9a8983ce151 |
| tests/audit_static_export.py | 4c8ad5731c78934aff04522e816277b6b2a6ac1b |
| tests/test_static_export_audit.py | 0a09f2cb8362203a83884a1024c59a210505c0bb |
| tests/rebuild_compare.py | 7976440e06ac89214ddc41702a327b5d384e11a9 |
| tests/e2e/bootstrap.spec.ts | c62ee93403740dbf9adecbb179e70246935482d5 |
| tests/catalog-launch.test.ts | eef7f85b72e3f0e218afc4197fc83c855684a9b4 |
| tests/export-fixture-markers.json | 5ad750136ccf7a268a10e5f1eba38f38a78f29aa |
| src/app/globals.css | d0e25c6cf7e69b5c1d27ecad3b36b4bdc864a15b |
| src/app/layout.tsx | 8b52c16f2120110c7436d95b9a0ce2f0f07fc6af |
| src/app/page.tsx | 9d961a1c3360f7ad750bbb62a85521bac3f5b581 |
| src/app/not-found.tsx | f883e9730226677e2b61b7dcb5dc8c6327c832b6 |
| src/app/site-metadata.ts | 783803d8c68475491c6bb927971d94124c318677 |
| src/content/release.ts | 5f7e5b77002fac3df2982b752144a8c6ff05d566 |
| src/content/authorization-snapshot.ts | 1ee275f4e9bdb09717353c3d0c024b3d46c963b7 |
| src/domain/contracts.ts | 11658757d0b011c7b34e6196ae23968b98ef77ae |
| src/domain/launch-policy/index.ts | 1c8a02c9189172e89021376d7211d673369dcd12 |
| src/domain/catalog/index.ts | 1bdc3042b82f765e5ff98705c9f49d06db7615ff |
| src/domain/channels/index.ts | acafa786322f178b6e026dd252329f477fb56fdd |

### Visual Context Lock (SHA-256, não Git blob)
Referência GOODZ_Urban_Approved_Reference_v1.0.jpeg, 645256 bytes: `b566c8275e56f849588f1f979bea814c742c26588286122cd26935037407893e`. Digital Asset Pack v1.0, 39486210 bytes: `f591f2b05e144ad29394c5a0c33342f9b0c8801bbb4e8a0d9d5cfa21500d2387`. Na preparação desta ordem, os dois arquivos da Library foram copiados apenas para área isolada de revisão, sem Git; hashes coincidem, ZIP CRC OK, 135 membros, 134/134 hashes internos, 129 registros centrais, 59 raster, 41 SVG e nenhuma fonte binária. Não inferir licença, segurança estrutural de cada asset ou homologação pelos hashes. Executor deve obter os mesmos bytes por acesso autorizado fora do repositório e revalidar, não buscar o arquivo empresarial privado por CI. Sem acesso a referência e inventário corretos, BLOCKED para implementação visual e aceite.

## FILES / SOURCES TO READ
Leia AGENTS, hierarquia do README digital e todas as fontes do lock; compare registro de fechamento da PR #8, código src/app, src/content e src/domain, todos os testes/configs relevantes, guard e workflow. Leia Brand Guidelines e requisitos empresariais públicos quando necessário; nenhum acesso a originais comerciais. Verificar referência JPEG e manifesto visual localmente; a imagem representa ACTIVE, não PRE_LAUNCH. Não inferir homologação ou novos produtos pelo mockup. Não importar o ZIP ou screenshots ao Git.

## PREFLIGHT
1. Confirmar repo, main, árvore, ausência de PR concorrente, ruleset e CI da base; validar todos os fingerprints. Se divergência crítica, STALE e parar; não rebase/force-push sem autorização. Conferir worktree limpo e ambiente local, usar branch work/WEB-IMP-004 a partir da base apenas após validação. Versionar esta ordem primeiro no path docs/website/work-orders/WEB-IMP-004.md; revisar bytes e executar guard local antes de stage/commit/push. Registrar hash do WO e preflight; nenhuma implementação antes de o WO estar versionado e o preflight passar.
2. Reproduzir baseline com Node 24.22.3, pnpm 12.23.0, Python compatível com CI (3.12), versões fixas. Instalação congelada sem scripts, guard, 79 Python, 96 Vitest, 3 Playwright, lint, typecheck, audit, peers, inventário de licenças, build, export audit, segundo build e manifesto, whitespace. CI main prévio é evidência da baseline, não substitui preflight local. Se falha material preexistente ou dependência precisar de alteração fora do escopo, BLOCKED.
3. Inventariar apenas slots de assets VL-A02/03/04/05/06/07/09/10 pertinentes ao shell; para cada, registrar formato, origem, licença evidenciada ou pendente, hash, finalidade, metadados, condição de autorização/allowlist e adequação ao modo. Não introduzir arquivos. Lato 900 italic/900/700/400 é direção aprovada, nenhuma fonte binária no pacote; verificar caminho de obtenção e licença sem importar ou servir remotamente. Referência textual de fallback system-ui aprovada no Design System, mas uso temporário e diferenças de render devem ser explicitados. Sem autorização de publicação e validadores, não usar logo/foto/ícone/fontes reais no build. Não falsificar master em texto, CSS/SVG, base64, data URL, fonte remota ou imagem recriada. Registrar BLOCKED para fidelidade plena e solicitar decisão sobre qualquer desvio relevante antes de declará-lo aprovado.

## SCOPE / REQUIREMENTS (NECESSARY)
1. Tokens oficiais como fonte única em src/styles e integração Tailwind/CSS Variables. Berry Purple #450B65, Lime #DFFF51, Cream #FFF1DD, Deep Plum #25102E; ações primária Plum sobre Lime, secundária Cream sobre Berry; foco de alto contraste. Espaçamento 4/8/12/16/24/32/48/64px, radius 8/16/24px e pill quando pertinente, motion 120–200ms apenas quando útil e reduced motion. Tipografia com direção Lato documentada e fallback local permitido enquanto bloqueio de licença/allowlist persistir. Não duplicar hex ou alterar masters. Validar contraste real por estado, WCAG 2.2 AA (4.5:1 normal, 3:1 texto grande e controles/indicadores aplicáveis). Não usar Lime sobre Cream para texto normal.
2. Shell institucional sem operação comercial: header, navegação local acessível, main, hero Urban estrutural, section heading, aviso textual de pré-lançamento, footer, skip link e 404. Usar texto factual e slogan canônico “Bateu vontade? Vai de GOODZ.” e nome GOODZ AÇAÍ como conteúdo textual sem imitar logotipo. Não inventar história, pilares, datas, horários, contatos, endereço, condições de delivery ou promessa de venda. Usar somente seções reais da home e âncoras válidas; sem links para rotas ausentes. Preservar composição, hierarquia e alternância de superfícies do Visual Lock nos slots elegíveis a PRE_LAUNCH; omitir seções comerciais e links não autorizados. Sem arte oficial no export; placeholders exclusivamente em testes/local isolado, não renderizar imagem fictícia em PRE_LAUNCH. Não usar JPEG inteiro como background. Não criar fotos substitutas nem simular fidelidade final. Registrar matriz Visual Lock por seção, incluindo cada omissão, fallback e justificativa; qualquer desvio relevante exige aceite explícito. Não criar rotas além de / e 404 neste incremento.
3. Navegação: semântica HTML e landmarks, um h1, ordem de foco coerente, nomes acessíveis, skip link funcional, foco visível, navegação por teclado e reflow. Preferir solução nativa e mínima; menu móvel se necessário com estado acessível, Escape/retorno de foco se interação exigir, nenhum link oculto focável, fechar sem perda de contexto. Não tornar layout inteiro Client Component. Sem ações desabilitadas enganadoras, overlays, carrossel, autoplay, CTA fixo, analytics, tracking ou rede externa. Alvos preferencialmente 44px; demonstrar WCAG 2.2 AA para elementos existentes. Layout 320/375/768/1024/1440px, sem overflow, clipping ou foco coberto; zoom/reflow e reduced motion.
4. Preservar build imutável e validação real `bootstrapStatus` de PRE_LAUNCH não comercial. Domínio, snapshot, política de destinos, manifesto vazio e next.config preservados; nenhum fallback de compra, modo elevado por cliente, fixture em bundle, produto/canal visível, cardápio, preço, link marketplace/social ou CTA de pedido. 404 real, retorno ao início, metadata noindex/nofollow e sem canonical inventado, lang pt-BR. Qualquer comportamento ACTIVE/PREVIEW só teste isolado, não criar build público com fixtures. V03 preservado.
5. Testes: manter 79 Python + 96 Vitest + 3 E2E como baseline; adaptar asserções que representavam aparência técnica antiga (heading, zero links totais etc.) para invariantes equivalentes/mais fortes, registrar justificativa, preservar cobertura 404, noindex, ausência de compra, requests externos, exceções, recursos falhos, regressões de domínio/24 combinações/compatibilidade TS-Python. Ampliar E2E para todos os cinco viewports, navegação, skip link, foco/teclado, menu se existente, reflow, reduced motion, sem rede externa, ausência de links quebrados ou comerciais, 404 HTTP real. Testar contraste determinístico das combinações/estados realmente usados, acessibilidade manual com leitor de tela e keyboard; se ferramenta disponível não permitir execução, registrar pendência sem PASS fictício. Testar export integral e build A/B no SHA efetivo. Screenshot visual em 320/375/768/1024/1440, viewport/DPR/browser/fontes/mode/SHA e hashes, página inteira e seções; comparação qualitativa com referência, não pixel-diff enganoso. Imagens/screenshot ficam em ambiente autorizado fora do Git público e da CI pública; resumo sanitizado no Evidence Bundle. Sem teste visual aprovado, não declarar V04.
6. Auditor do export: pode atualizar apenas regras estritamente necessárias para árvore legítima alterada e âncoras locais validadas; conservar closed-tree, lista de destinos locais e tipos estritos, scanner de conteúdo/fixtures e negativos. Testar extras, assets/fontes não autorizados, URLs externas, anchors inexistentes ou ambíguos, source maps, links de compra, dados/fixtures e mudança legítima de chunks. Não liberar SVG inline arbitrário, data URLs, recursos remotos, binários, extensões genéricas ou diminuir cobertura para obter verde. Se ajuste toca fronteira de segurança, reclassificar ELEVATED e exigir evidência negativa reforçada e revisão independente; se não for estritamente necessário, não alterar. Manter guard e workflow atuais; qualquer necessidade de mudança de Publication Guard, formatos, allowlist, ledger de assets, dependência ou workflow além do escopo é BLOCKED até autorização própria.
7. Documentar implementação e limites nos arquivos existentes DESIGN_SYSTEM, UI_UX, README digital e índice de WOs; registrar V03 histórico como efetivado apenas com link de fechamento verificado e autorização atual. Não modificar decisões aprovadas nem status canônico de V04. Propor CHECKPOINT_DELTA-WEB-IMP-004.md no formato do guard, PROPOSED, com riscos, escopo entregue e gates ainda não satisfeitos; não promover checkpoint. Sem evidência de V04, identificar bloqueio de fechamento, não transformar esta ordem em aprovação parcial automática.

## OUT OF SCOPE / CLASSIFICAÇÃO
NECESSARY: fundação Urban e shell acima, testes de UX e preservação de controles. IMPORTANT: evidências preparatórias de qualidade sem afirmar V05; não adicionar analytics. FUTURE: catálogo/detalhe/filtros/seleção de canais/SEO completo (WEB-IMP-005), Lighthouse integrado e release (006), host/Access/Cloudflare/DNS (007), publicação homologada (008), checkout, carrinho, My Way transacional, login, pedidos, pagamentos, API, banco, backend. OUT OF SCOPE: publicar qualquer asset, ampliar formatos do guard, alterar allowlist/ledger de assets, fonte remota, importar ZIP, comercializar, inventar SKU/contatos/URL, acessar arquivo privado, privatizar, deploy, alterar rulesets, iniciar 005 ou executar merge. Se asset real se revelar necessário para completar V04, elaborar pedido de decisão separado com inventário mínimo, licença e validators necessários; nenhuma implementação dessa ampliação nesta ordem.

## ARCHITECTURE RULES / CONSTRAINTS
Server Components por padrão; Client Components pequenos só para interação. Sem runtime Next no host, cookies, ISR, API routes, dependência nova ou alteração de domínio. Tokens semânticos únicos; UI não toma decisões comerciais. Preserve source hierarchy, identidade e modo imutável. Sem segredos, binários, originais ou caminhos privados no repo, logs, screenshots públicos ou PR. Sem force-push, reescrita, bypass, merge ou deploy. Revisar bytes de cada candidato antes de stage/commit/push e executar guard/histórico; CI posterior não substitui revisão. Se fonte crítica mudar, STALE, parar e recompilar ordem com auditor.

## PATHS AUTORIZADOS
- Criar primeiro docs/website/work-orders/WEB-IMP-004.md (esta ordem); docs/website/work-orders/README.md, docs/website/README.md, docs/website/DESIGN_SYSTEM.md, docs/website/UI_UX.md, docs/website/CHECKPOINT_DELTA-WEB-IMP-004.md (proposto, sujeito ao guard). Nenhuma alteração ao CHECKPOINT, DECISIONS_LEDGER, Scope, DoD, backlog, manifesto ou fontes empresariais nesta execução.
- src/app/globals.css, layout.tsx, page.tsx, not-found.tsx; src/app/site-metadata.ts somente se ajuste textual necessário preservando contrato de robots; src/components/ e src/styles/ somente .tsx/.ts/.css estritamente necessários. Sem nova rota, sem alteração src/domain ou src/content.
- tests/e2e/ (somente TS), testes unitários de tokens/componentes necessários sob tests/ (.ts/.tsx/.css), tests/audit_static_export.py e tests/test_static_export_audit.py apenas conforme cláusula 6; tests/site-metadata.test.ts apenas se necessário e sem enfraquecer cobertura. Não modificar guard, workflow, lockfile, configs ou public/. Outros paths exigem autorização própria.

## ACCEPTANCE CRITERIA
- AC01: Context Lock integral na base e visual hashes verificados pelo executor, baseline 178 testes e preflight documentados, WO versionado antes de código, sem mudanças fora dos paths; V01–V03 preservados.
- AC02: tokens oficiais exatos, sem duplicação semântica; contraste medido em combinações/estados, fallback de fonte identificado; componentes reutilizáveis sem dependência nova; WEB-R01/23 rastreados.
- AC03: shell funcional, home e 404 com estrutura semântica, skip link, navegação local válida, responsividade 320/375/768/1024/1440 e nenhum overflow; teclado/foco/reflow/reduced motion verificados; avaliação manual e limites de leitor de tela registrados.
- AC04: PRE_LAUNCH permanece não comercial, 404 HTTP real e noindex/nofollow, zero oferta/CTA/destino externo/fixture/asset não autorizado, sem nova rota ou ativação; validação de domínio usada de fato; regressões 24/24 preservadas.
- AC05: Visual Lock comparado por seção com referência verificável e screenshots por viewport; diferenças/omissões/licenças documentadas, sem inventar fotografia/logo ou aprovação. Gate visual e V04 dependem de aceite do proprietário e evidências exigidas no DoD; falta de licença/asset/aceite relevante = BLOCKED para fechamento definitivo, não PASS automático. Não prometer fidelidade plena usando fallback.
- AC06: regressões, lint/typecheck, audit/peers/licenças, guard e histórico, whitespace, auditorias de export fechado, dois builds limpos com manifestos idênticos na mesma plataforma e CI do head efetivo verdes; negativos de alterações legítimas do scanner preservados/ampliados.
- AC07: PR no mesmo ID/branch, Evidence Bundle rastreável, Checkpoint Delta PROPOSED, nenhum HIGH/CRITICAL conhecido, nenhuma publicação/merge/005; riscos residuais e bloqueios explicitamente classificados. Não emitir próximo WO nem promover checkpoint.

## TESTS / EVIDENCE
Executar antes/depois e registrar exit codes: `python scripts/validate_source_pack.py`; `python -m unittest discover -s tests -v`; `python -m py_compile scripts/validate_source_pack.py` e scripts/testes envolvidos; `pnpm install --frozen-lockfile --ignore-scripts`; `pnpm run lint`; `pnpm run typecheck`; `pnpm run test`; `pnpm audit --audit-level=high`; `pnpm peers check`; inventário via tests/ci_evidence.py segundo workflow; `pnpm run build` com SOURCE_COMMIT SHA completo conforme CI; `python tests/audit_static_export.py --directory out --manifest ...`; `pnpm run test:e2e`; `python tests/rebuild_compare.py --first-manifest ... --second-manifest ...` conforme CI, fora do repo para manifestos. `git diff --check BASE...HEAD`; `python scripts/validate_source_pack.py --commits BASE..HEAD`; revisar todos os commits e bytes localmente antes de push. Transition gate conforme workflow se acionado; jamais promover checkpoint durante execução. Registrar hashes A/B, contagem/bytes, plataforma e SHA efetivo (PR head vs merge checkout). Não afirmar igualdade entre plataformas ou SHAs diferentes. Screenshots só fora do repositório e sem publicação de assets/fixtures. Não executar release/host ou simular resultados Lighthouse; V05/006 permanecem futuros.

## DELIVERABLES / REVIEW FORMAT
WO versionado, código e testes restritos, revisão de documentação e delta proposto, branch work/WEB-IMP-004, PR draft com título [WEB-IMP-004] Design System Urban e shell institucional. Commit inicial da ordem após validação local; demais commits pequenos, fast-forward push, sem força. Evidence Bundle em português brasileiro: base/head/árvore e fingerprints, preflight com versões e resultados, AC01–AC07 esperado/observado e status PASS/FAIL/BLOCKED, paths e decisões, matriz de viewports/estados/contraste/teclado, revisão visual por seção, inventário e licença/autorização por asset, regressões e testes novos, exit codes, links de CI, hashes A/B e contagens, riscos/falhas corrigidas, evidências/diff, limites e Checkpoint Delta. Diferenciar verificação do executor, CI e aceite humano. Não postar referência JPEG, screenshots com assets não liberados ou evidência privada. Rollback após eventual merge autorizado: nova PR de revert pelo SHA de squash efetivo em main; não reescrever histórico.

## STOP CONDITION
Parar antes de código se Context Lock/preflight de referência e inventário falhar, se alteração externa tornar contexto STALE ou se a execução exigiria extrapolar escopo. Se shell seguro puder ser implementado dentro deste WO com referência/inventário verificados, apresentar resultado técnico para auditoria, sem confundir render parcial com visual aprovado. Se gate visual/asset/licença/aceite impedir V04, manter PR draft e indicar BLOCKED para fechamento, com decisão mínima necessária; não avançar 005. Se houver correções, mesmo WO/PR. Aguardar auditor independente, aceite visual/proprietário e fechamento protegido; nenhum merge ou promoção pelo executor.

## Adendo de escopo autorizado pelo proprietário — 04/12/2026

O proprietário autorizou a construção da página visual GOODZ Urban usando exclusivamente os cinco WebP conceituais registrados em `docs/website/INSTITUTIONAL_ASSET_MANIFEST.json`: hero, três estudos visuais e mural institucional. Este adendo substitui apenas a proibição anterior de importar esses cinco arquivos e autoriza o validador WebP estrutural, seus testes negativos, o manifesto institucional e a ligação efetiva dessa validação ao build. Permanecem obrigatórios os hashes, limites, registros de origem/licença/autorização, árvore de export fechada e allowlist comercial vazia. As imagens não comprovam produtos, composição, ingredientes, preços, disponibilidade, canais operacionais ou vendas. PRE_LAUNCH, 404 real, Publication Guard, restrições a fontes e conteúdo comercial, ausência de deploy/merge e vedação de WEB-IMP-005 continuam vigentes. Nenhum outro asset ou formato está autorizado.

### Liberação dos arquivos exatos e da PR

Autorização expressa posterior do proprietário para publicação no repositório público dos cinco WebP já registrados, da marca empilhada derivada, das quatro faces Lato identificadas por SHA-256 e do aviso original SIL OFL 1.1. Aplicar somente os arquivos exatos em PRE_LAUNCH. Após validar os bytes, o export e os testes, enviar a branch existente, retirar a PR #10 de rascunho e validar o CI. Merge, deploy, conteúdo comercial e promoção de checkpoint permanecem fora do escopo.
