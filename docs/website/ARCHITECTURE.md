# Architecture — proposta

## Camadas
Storefront estático e responsivo > componentes e tokens > domínio de catálogo e política de publicação > configuração de canais > links externos. Um build reproduzível gera apenas dados públicos autorizados; nenhum acesso ao arquivo privado no runtime ou CI público.
Módulos lógicos: catalog, launch-policy, channels, design-system, content/SEO. Tipos e validação de schema, adaptadores simples e testes puros. Sem microserviços, banco, CMS, API própria, login de clientes ou filas na V1. Não criar interfaces vazias para futuro.

## Stack em avaliação (WEB-ADR-008)
- Astro + TypeScript: candidato preferencial para vitrine estática, JavaScript apenas onde necessário; React opcional somente com necessidade.
- Next.js + TypeScript, export estático: candidato se experiência React e evolução full-stack justificarem; recursos server-side exigem mudança de modo/infraestrutura.
- HTML/CSS/TS sem framework: menor dependência; maior esforço manual para catálogo e evolução.

Escolha pendente. Critérios: desempenho medido, simplicidade, experiência do executor, portabilidade, segurança e custo total para uso comercial. Não fixar versões sem preflight; lockfile obrigatório na implementação.

Referências oficiais consultadas em 28/11/2026: https://docs.astro.build/en/concepts/islands/ e https://nextjs.org/docs/app/guides/static-exports.

## Evolução
Preservar contratos de catálogo, IDs e canais. Loja própria futura exige novo Work Order, modelagem de pedidos, segurança de pagamentos e avaliação HIGH_ASSURANCE quando aplicável; nenhum checkout agora.
