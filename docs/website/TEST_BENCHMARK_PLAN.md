# Test / Benchmark Plan — baseline candidata à aprovação final

## Discovery (agora)
CI documental obrigatório, links, rastreabilidade de IDs, completude, escopo somente docs, diff e revisão de publicação. Sem afirmar testes de aplicação executados.

## Implementação futura
Unit: schema, IDs duplicados, estados PREVIEW/PRE_LAUNCH/ACTIVE e modo inválido, 8 combinações de habilitação dos três canais, gate de catálogo, destinos HTTPS/host/path inválidos, zero/um/vários canais, revogação e ausência de dados privados.
Integração/build: renderizar apenas dados allowlisted, auditar HTML/JS/JSON/sitemap/metadados, confirmar ausência de oferta preliminar; verificar bundle e assets. E2E: home/catalog/detail, seletor, navegação por teclado, tamanho de tela, link externo interceptado (sem pedido real), fallback e rollback. Lint, typecheck, build e dependências.
Acessibilidade: WCAG 2.2 AA como meta, testes automatizados e manuais; Lighthouse não prova conformidade.
Performance: metas Lighthouse 95+ nas quatro categorias (performance/acessibilidade/best practices/SEO), em páginas representativas de modo ACTIVE com conteúdo homologado ou fixture sanitizada equivalente. Medir 3 rodadas mobile em ambiente fixado e registrar mediana, ferramenta/versão, perfil, rede, CPU e artefatos. LCP <= 2,5 s; INP <= 200 ms; CLS <= 0,1 como metas de campo p75 quando houver amostra suficiente. INP não é métrica de laboratório Lighthouse; usar interação sintética como evidência parcial e monitoramento de campo posterior se aprovado. Sem resultado inventado.
Security gate: nenhum HIGH/CRITICAL conhecido sem tratamento; zero exposição detectada na cobertura auditada.

## Toolchain e export estático (direção aprovada; testes propostos)
Unit via Vitest, E2E via Playwright com servidor estático servindo out/ e links externos interceptados. ESLint CLI, tsc --noEmit, pnpm install --frozen-lockfile e next build; comandos finais definidos no preflight. Testar 3 modos x 8 combinações de canais, configurações inválidas, slugs e 404, navegação sem JavaScript onde aplicável, deep link direto e refresh, não publicar SKU revogado, imagens responsivas e dimensões. Inspecionar todos os arquivos do export (inclusive RSC, sitemap, metadados e sourcemaps); nenhum runtime/API necessário. Preview remoto: HTTP anônimo negado em aliases e URLs diretas; autenticado permitido. Smoke do host: HTTPS, headers, rotas, cache e rollback seguro sem reativação indevida. Registrar versões, base/head, hash do artefato, logs sanitizados e evidências. Nenhum teste de aplicação foi executado neste discovery.

## Cloudflare e UX
Testar rotas diretas/404, HTTPS, headers, proteção anônima de hash/branch/raiz/custom onde servirem preview, artefato identificado e equivalência do upload; rollback sem reativar destinos revogados. UX aprovada: 320/375/768/1024/1440px, reflow/zoom, foco, teclado, leitor de tela, contraste dos tokens, reduced motion, categorias vazias e variante não liberada. Nenhum teste de aplicação executado agora.

## GOODZ Urban e Direct Upload
Casos de teste: revisar Home, Cardápio, detalhe, seletor de canais, pré-lançamento e 404 em 320/375/768/1024/1440px; snapshots de referência somente após wireframes aprovados; revisão humana da identidade e contraste de todos os estados; teclado/foco, Escape/retorno de foco se diálogo, reflow, reduced motion, sem conteúdo coberto por CTA fixo. Validar fontes/licenças e assets autorizados; sem usar mockup como foto real. Testar rejeição de manifesto adulterado, arquivos extras, modo errado, artefato de origem não aprovada e falta de autorização; verificar que release não recompila. Testar endpoints reais e recuperação segura só quando serviço autorizado. Nenhum desses testes de aplicação/deploy foi executado no discovery.

## Rastreabilidade dos gates
WEB-R01/07/21/23/24: revisão visual, acessibilidade, snapshots aprovados e E2E UX. WEB-R02/03/04/05/06/10/12: unit de domínio, matriz 24 combinações, negativos e inspeção de build. WEB-R08/15: metadados/conteúdo e revisão de fontes antes de release. WEB-R09/13: guard, rede, histórico/diff, artefato e dependências. WEB-R17/18/19: instalação limpa, lint/typecheck/build, E2E e benchmark. WEB-R14/20/22: manifesto, testes negativos de release, Access, smoke e rollback. WEB-R16: verificação administrativa pós-conclusão. WEB-R11: não implementado por padrão; gate separado se aprovado. Ver [DoD](DEFINITION_OF_DONE.md) e [Backlog](BACKLOG.md). Nenhum teste de aplicação executado.
