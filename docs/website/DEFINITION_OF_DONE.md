# Definition of Done — baseline aprovada

## Discovery
| Gate | Evidência necessária |
|---|---|
| D01 Fonte de verdade | Context Lock válido; base, fingerprints e heads público/privado conferidos |
| D02 Decisões | ADRs aprovados/inherited preservados; WEB-ADR-017 pendente atribuído ao preflight |
| D03 Completude | 20 documentos canônicos em docs/website, links locais resolvidos, IDs únicos; relatório e delta anexos |
| D04 Rastreabilidade | 24 requisitos com critérios verificáveis, classe, incremento e teste/gate; backlog ordenado |
| D05 Coerência | Arquitetura estática, UX Urban, fail-closed, allowlist, contratos e Direct Upload coerentes |
| D06 Privacidade e escopo | Somente Markdown autorizado; nenhuma implementação, original, serviço, deploy ou mudança de visibilidade; guard preservado |
| D07 Auditoria | Evidence Bundle base/head, diff, checks do head, findings e riscos; nenhum HIGH/CRITICAL conhecido; CI obrigatório verde |
| D08 Aprovação e merge | Aceite final explícito do proprietário, promoção do Checkpoint Delta na mesma PR, CI do head final verde, merge autorizado e releitura de main |

D01–D07 auditáveis antes do aceite. D08 não pode ser autodeclarado pelo executor. Não iniciar implementação antes de D08.

## V1 técnica (gates de implementação)
| Gate | Critério objetivo |
|---|---|
| V01 Governança | WEB-IMP-001 aprovado; guard de software/ativos autorizados, negativos e fronteira protegida, CI/rulesets eficazes |
| V02 Build | Instalação limpa, lockfile; lint/typecheck strict/unit/build PASS; out/ reproduzível quanto a conteúdo/manifesto definido, sem runtime |
| V03 Domínio | IDs únicos/estáveis, 24 combinações modo/canais, negativos relevantes, 404 real, zero caminhos de compra não autorizados |
| V04 UX | Rotas/estados aprovados, E2E nas dimensões previstas, teclado, foco, leitor de tela, reflow, contraste; revisão humana Urban e licenças dos assets exibidos |
| V05 Qualidade | Lighthouse 95+ nas quatro categorias com protocolo de 3 rodadas e mediana; WCAG 2.2 AA manual/automática; LCP/INP/CLS como metas de campo quando houver amostra, ausência explicitada sem simular PASS |
| V06 Segurança | Zero HIGH/CRITICAL conhecidos; cobertura/limites do scanner descritos; nenhum dado privado, segredo, SKU não aprovado ou fixture no release público; headers e preview protegido comprovados |
| V07 Release | WEB-ADR-017 resolvido antes de contratar/deploy; autorização, manifesto e origem/run/modo verificados, Direct Upload sem rebuild, deployment ID, smoke e recuperação segura comprovados |
| V08 Conteúdo | Site publicado em modo autorizado PRE_LAUNCH ou ACTIVE; conteúdo exibido homologado, canonical/indexação coerentes, política de privacidade revisada; nenhum canal real não liberado |
| V09 Encerramento | NECESSARY técnicos satisfeitos, PRs mescladas, docs/checkpoint atualizados, auditoria final e validação remota |

Status de V01 e V02: APPROVED, integração e CI pós-merge das PRs #6 e #7 validados. V03: AC01–AC07 PASS técnico de WEB-IMP-003, matriz 24/24, auditoria e aceite do proprietário registrados; efetivação condicionada ao fechamento protegido e validação da main da PR #8, conforme [Checkpoint Delta](CHECKPOINT_DELTA-WEB-IMP-003.md). Domínio sintético, 404 real do bootstrap; rotas comerciais no WEB-IMP-005. V04–V09 pendentes. Nenhum deploy, homologação comercial ou publicação.

Validação funcional do fluxo comercial deve ocorrer com fixtures sintéticas em testes/preview protegido enquanto os dados reais não forem liberados; nenhuma fixture ou rota preliminar no PRE_LAUNCH público. PRE_LAUNCH não dispensa os gates V01–V09 nem a homologação do conteúdo institucional exibido. WEB-R11 IMPORTANT não bloqueia V1. WEB-R16 pós-conclusão não é condição circular para terminar V1.

## Gate comercial ACTIVE separado
Operação, regularização e condições de delivery confirmadas; identificação, conteúdo, fotos/licenças, volumes, alergênicos aprovados; ao menos um SKU e um canal elegível, URL oficial e propriedade verificadas; preço somente se homologado; autorização explícita e release/smoke V07. Sem evidência: ACTIVE BLOCKED. V1 técnica em PRE_LAUNCH não equivale a abertura comercial; esta distinção foi aprovada pelo proprietário em 28/11/2026.

## Pós-conclusão
WEB-ADMIN-001: privatização após V1 concluída e autorização específica; verificar regras/CI/host/acesso antes e depois. Não prometer revogar clones públicos.

## Evidência visual complementar (delta aprovado)
Para V04/V05, exigir revisão humana da implementação contra [Visual Lock](VISUAL_LOCK.md), screenshots em viewports de referência e aceite explícito do proprietário de qualquer divergência relevante, com licenças e hashes de assets. Usar Digital Asset Pack v1.0 identificado em [inventário](VISUAL_ASSET_MANIFEST.md); conferir SHA-256, licença e allowlist antes de importar qualquer asset. Aceite dos candidatos não substitui aprovação do render real. Este delta não dispensa requisitos anteriores nem modifica a conclusão do discovery histórico.
