# Requirements — baseline V1 candidata à aprovação final

24 requisitos estáveis. [Decisões](DECISIONS_LEDGER.md), [catálogo](../03-menu/PRODUCT_CATALOG.md), [requisitos empresariais](../00-project/REQUIREMENTS.md), [testes](TEST_BENCHMARK_PLAN.md) e [backlog](BACKLOG.md).

| ID | Requisito | Origem | Classe | Aceite verificável | Incremento |
|---|---|---|---|---|---|
| WEB-R01 | Identidade consistente | ADR empresarial 001–004 | NECESSARY | Master autorizado, tokens coerentes; origem/licença/hash dos assets | WEB-IMP-004 |
| WEB-R02 | Catálogo sanitizado | R03/R05/R11, WEB-ADR-012 | NECESSARY | Rejeitar item não liberado; ausência em HTML, JS, RSC, JSON, sitemap e assets; fixtures só preview/teste | WEB-IMP-003 |
| WEB-R03 | IDs estáveis | R03 | NECESSARY | Unicidade de id/slug/SKU, relação variante-produto, comparação com export aprovado antes de publicar | WEB-IMP-003 |
| WEB-R04 | Conversão multicanal | WEB-ADR-003/011 | NECESSARY | 8 combinações dos 3 canais; ordenação configurável e destinos elegíveis | WEB-IMP-003/005 |
| WEB-R05 | Zero canais elegíveis | WEB-ADR-003/012 | NECESSARY | Informação sem CTA/link de compra acessível | WEB-IMP-005 |
| WEB-R06 | Destinos autorizados | R11, WEB-ADR-011/012 | NECESSARY | Rejeitar esquema, host/path não permitidos, credenciais e destino não aprovado; validar propriedade antes de ativar | WEB-IMP-003/007 |
| WEB-R07 | UX responsiva acessível | WEB-ADR-006/018 | NECESSARY | Teclado, foco, leitores de tela, zoom/reflow e contraste conforme WCAG 2.2 AA | WEB-IMP-004/006 |
| WEB-R08 | SEO coerente | Scope, WEB-ADR-009 | NECESSARY | Sitemap/canonical e status por modo; preview protegido/noindex; sem metadados fictícios | WEB-IMP-005/007 |
| WEB-R09 | Privacidade | ADR empresarial 009, R11 | NECESSARY | Sem dados privados, coleta de clientes/pagamento ou tracking por padrão; revisar rede, bundle e política | WEB-IMP-001/006 |
| WEB-R10 | Separação de domínios | WEB-ADR-007 | NECESSARY | Regras puras de catálogo/política/canais testadas sem React, host ou provedor | WEB-IMP-003 |
| WEB-R11 | Métricas condicionais | Scope IMPORTANT | IMPORTANT | Não implementar por padrão; se aprovada separadamente, medir clique sem confundir com venda e revisar privacidade | FUTURE-ANALYTICS |
| WEB-R12 | Ciclo de lançamento | WEB-ADR-009/012 | NECESSARY | 3 modos x 8 combinações; default não comercial; modo inválido rejeitado; sem compra em preview/pré-lançamento | WEB-IMP-003/005 |
| WEB-R13 | Segurança do repo público | WEB-ADR-010/012 | NECESSARY | Guard preservado, allowlist de assets, rejeitar originais/segredos no Git, CI e artefatos; sem acesso ao privado | WEB-IMP-001/006 |
| WEB-R14 | Reversão operacional | WEB-ADR-009 | NECESSARY | Release seguro desabilita canal; rollback/rebuild e cache testados sem reativar revogados | WEB-IMP-007 |
| WEB-R15 | Conteúdo de delivery | R08/R11 | NECESSARY | Regiões, condições e horários somente com fonte autorizada; sem simular disponibilidade | WEB-IMP-005/008 |
| WEB-R16 | Privatização segura | WEB-ADR-010 | NECESSARY pós-conclusão | Checar plano, rulesets, CI, acesso, forks e continuidade; ação separada autorizada | WEB-ADMIN-001 |
| WEB-R17 | Stack aprovada | WEB-ADR-008 | NECESSARY | Versões estáveis compatíveis fixadas; lockfile e instalação limpa | WEB-IMP-002 |
| WEB-R18 | Export estático | WEB-ADR-013 | NECESSARY | out/ servido sem runtime Next, rotas pré-geradas, 404 real no host, sem APIs runtime | WEB-IMP-002/005/007 |
| WEB-R19 | Qualidade e portabilidade | WEB-ADR-014/015 | NECESSARY | Lint/typecheck/unit/build/E2E e benchmark; evidências do head e host | WEB-IMP-002/006/007 |
| WEB-R20 | Cloudflare Pages | WEB-ADR-015/017 | NECESSARY | HTTPS, headers, rotas, acesso protegido e recuperação comprovados | WEB-IMP-007 |
| WEB-R21 | UX mobile-first | WEB-ADR-006/018 | NECESSARY | Rotas/estados aprovados, 320/375/768/1024/1440px, teclado e reflow; sem conteúdo não liberado | WEB-IMP-004/005/006 |
| WEB-R22 | Integridade de release | WEB-ADR-016/012 | NECESSARY | Origem/run/modo e manifesto SHA-256 verificados; rejeitar extras, symlink, path inseguro, adulteração e falta de aprovação; sem rebuild | WEB-IMP-006/007 |
| WEB-R23 | Identidade Urban | WEB-ADR-019/020 | NECESSARY | Revisão visual humana, masters/paleta intactos, tokens e estados coerentes | WEB-IMP-004 |
| WEB-R24 | Navegação do cardápio | WEB-ADR-018/020 | NECESSARY | Categorias elegíveis, escolha explícita de variante quando múltiplas, vazio/404/indisponibilidade, CTA condicionado | WEB-IMP-005/006 |

Incrementos são sequência proposta, não autorizações. Requisitos cruzados exigem validação integrada. WEB-R11 não bloqueia V1; WEB-R16 ocorre após conclusão. Dados comerciais, domínio, serviços e licenças reais não homologados.
