# Requirements — V1 (propostas de implementação)

Referências: [decisões](DECISIONS_LEDGER.md), [catálogo](../03-menu/PRODUCT_CATALOG.md), [requisitos empresariais](../00-project/REQUIREMENTS.md).

| ID | Requisito | Origem | Critério proposto |
|---|---|---|---|
| WEB-R01 | Identidade consistente | ADR empresarial 001–004 | Masters e tokens aprovados |
| WEB-R02 | Catálogo público sanitizado | R03, R05, R11 | Apenas conteúdo explicitamente liberado; dados preliminares ausentes do build |
| WEB-R03 | IDs estáveis | R03 | Preservar produto/variante e SKU |
| WEB-R04 | Conversão multicanal | WEB-ADR-003/011 | WhatsApp, iFood, 99Food configuráveis individualmente |
| WEB-R05 | Zero canais elegíveis | WEB-ADR-003 | Sem CTA transacional; estado informativo |
| WEB-R06 | Destinos autorizados | R11, WEB-ADR-011 | HTTPS, host e formato permitidos por canal; propriedade verificada; rejeitar destino arbitrário |
| WEB-R07 | UX responsiva acessível | WEB-ADR-006 | Teclado, foco, leitor de tela, contraste, sem overflow |
| WEB-R08 | SEO coerente | Escopo | Preview protegido e não indexado; sem oferta fictícia |
| WEB-R09 | Privacidade | ADR-009, R11 | Sem dados de clientes/pagamento ou comerciais privados |
| WEB-R10 | Separação de domínios | WEB-ADR-007 | Catálogo independente dos canais |
| WEB-R11 | Métricas condicionais | IMPORTANT | Clique de saída não equivale a venda; sem rastreamento por padrão |
| WEB-R12 | Ciclo de lançamento | WEB-ADR-009 | Preview protegido, pré-lançamento sem compra, operação ativa só com gates |
| WEB-R13 | Segurança do repositório público | WEB-ADR-010 | Nenhum segredo/original em código, histórico, CI, logs, artefatos ou bundle |
| WEB-R14 | Reversão operacional | WEB-ADR-009 | Retornar a estado não comercial; desabilitar canal sem afetar os demais |
| WEB-R15 | Conteúdo de entrega | R08, R11 | Somente regiões, horários e condições confirmados; sem prometer disponibilidade em tempo real |
| WEB-R16 | Privatização futura segura | WEB-ADR-010 | Verificar plano, rulesets, CI, acesso, hospedagem, forks e continuidade; não executar nesta fase |
| WEB-R17 | Stack aprovada | WEB-ADR-008 | Next.js + React + TypeScript; versão estável fixada e build reproduzível |
| WEB-R18 | Export estático aprovado | WEB-ADR-013 | out/ funciona sem servidor Next, todas as rotas liberadas pré-geradas; 404 real e sem APIs runtime |
| WEB-R19 | Qualidade e portabilidade | WEB-ADR-014/015 | Lockfile, typecheck strict, lint, testes, artefato e rollback validados no host escolhido |
| WEB-R20 | Cloudflare Pages | WEB-ADR-015 | Artefato estático, HTTPS, rotas, recuperação e proteção comprovados |
| WEB-R21 | UX mobile-first | WEB-ADR-006/018 | Rotas/estados, reflow, teclado, 404 e ausência de conteúdo não liberado |
| WEB-R22 | Integridade de release | WEB-ADR-016 | Artefato identificado por SHA/manifesto, deploy autorizado sem rebuild divergente e preview protegido |
| WEB-R23 | Identidade digital Urban | WEB-ADR-019 | Energia visual GOODZ Mood, masters e paleta preservados; componentes e estados coerentes |
| WEB-R24 | Navegação e estados do cardápio | WEB-ADR-018/020 propostos | Fluxo por categoria e variante, estados vazios e indisponíveis, navegação por teclado e sem oferta preliminar |

Metas propostas de desempenho e acessibilidade em [Test Plan](TEST_BENCHMARK_PLAN.md). Nenhuma homologação comercial foi presumida.
