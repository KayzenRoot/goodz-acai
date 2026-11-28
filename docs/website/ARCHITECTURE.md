# Architecture — direção aprovada e detalhamento v1.0

## Stack aprovada
Next.js + React + TypeScript (WEB-ADR-008). App Router e export estático aprovados (WEB-ADR-013). A V1 não exige runtime de aplicação. Next.js gera HTML, CSS, JS e assets em out/ via next build. Server Components executados no build; Client Components somente onde interação exige, sem hidratação global desnecessária. Rotas de catálogo geradas a partir de slugs publicados com generateStaticParams; inexistentes retornam 404. Sem cookies/headers de requisição, Server Actions, rotas dinâmicas sem parâmetros gerados, ISR ou otimização padrão de next/image que exige servidor. Imagens previamente otimizadas ou loader compatível avaliado, dimensões e formatos responsivos.

## Camadas aprovadas e estrutura proposta
- src/app: layout e rotas; páginas iniciais, cardápio, produto, sobre, delivery e contato conforme UX aprovada.
- src/components: componentes reutilizáveis; src/styles: tokens semânticos.
- src/domain/catalog, launch-policy, channels: regras puras e tipadas sem dependência de React ou provedor.
- src/content: exclusivamente dados públicos permitidos e fixtures identificadas; nenhum acesso ao arquivo empresarial.
- public: assets autorizados mediante política e manifesto; não copiar kits integrais.
- tests: unitários, integração/build e E2E. Não criar diretórios vazios para funcionalidades futuras.
Estrutura final depende de preflight e desenho de rotas. GOODZ Urban aprovado (WEB-ADR-019) orienta componentes; design tokens e wireframes aprovados (WEB-ADR-018/020). Preservar documentação existente, sem monorepo ou microsserviços antecipados.

## Toolchain aprovada (WEB-ADR-014)
Tailwind CSS e CSS Variables para tokens; CSS nativo onde suficiente; evitar duplicação de estilos. TypeScript strict; Zod para validação de dados/config na fronteira do build; pnpm com lockfile e instalação congelada; ESLint via CLI compatível; Vitest para regras puras; Playwright para E2E. Node LTS suportado pelo Next e host, versões estáveis e corrigidas fixadas no preflight; avaliar dependências e licenças. Não adicionar bibliotecas sem necessidade demonstrada.

## Política de lançamento e dados
Build imutável por modo PREVIEW/PRE_LAUNCH/ACTIVE; padrão não comercial. Validar antes de renderizar. Config inválida falha fechado: abortar publicação ou produzir estado seguro, nunca ativar venda. Apenas conteúdo público aprovado no artefato; nenhum dado preliminar em bundles, payloads RSC, sitemap ou assets. Seleção e prioridade de canais por configuração versionada; mudanças exigem novo build e deploy, não disponibilidade em tempo real. Não usar armazenamento local ou parâmetro de URL para elevar estado comercial. Preview exige proteção de acesso do host em todos os aliases; site estático não implementa autenticação por si só.

## Evolução
Sem banco, login, backend, CMS, filas, checkout ou pagamentos na V1. Comércio próprio futuro exige novo Work Order, contratos de pedidos e avaliação de risco HIGH_ASSURANCE quando aplicável. Migração para runtime Next.js ou arquitetura alternativa mediante ADR, preservar componentes/domínio compatíveis, não prometer custo zero de migração.

## Referências
https://nextjs.org/docs/app/guides/static-exports
https://nextjs.org/docs/app/getting-started/server-and-client-components
https://nextjs.org/docs/app/getting-started/deploying

## Hospedagem
Cloudflare Pages aprovado (WEB-ADR-015). Direct Upload do artefato auditado via GitHub Actions aprovado (WEB-ADR-016), com Wrangler fixado e gate de release condicionado ao preflight. Sem Pages Functions ou Workers na V1. Ver DEPLOYMENT.md. Nenhum projeto criado.
