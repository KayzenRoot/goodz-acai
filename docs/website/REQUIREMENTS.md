# Requirements — proposta V1

Todos os requisitos abaixo são propostos para revisão, exceto quando decorrem de decisão aprovada. Referências: [decisões](DECISIONS_LEDGER.md), [catálogo](../03-menu/PRODUCT_CATALOG.md), [requisitos empresariais](../00-project/REQUIREMENTS.md).

| ID | Requisito | Origem | Critério proposto |
|---|---|---|---|
| WEB-R01 | Identidade consistente | ADR empresarial 001–004 | Masters e tokens aprovados; sem logotipo improvisado |
| WEB-R02 | Catálogo público sanitizado | R03, R05, R11 | Só SKUs explicitamente liberados entram na vitrine comercial |
| WEB-R03 | Identidade de produto e SKU estável | R03 | Não recriar IDs; manter relação produto/variante |
| WEB-R04 | Encaminhamento multicanal | WEB-ADR-003 | Canal configurável; nenhum destino desabilitado é acionável |
| WEB-R05 | Estado sem canais ativos | WEB-ADR-003 | Sem CTA de compra ou mensagem de pedido confirmado; informação verdadeira |
| WEB-R06 | Destinos comerciais autorizados | R11, WEB-ADR-003 | Validar URL, propriedade, esquema e destino; não expor dados pessoais |
| WEB-R07 | UX responsiva e acessível | WEB-ADR-006 proposto | Fluxos por teclado, contraste e leitura de tela; sem overflow |
| WEB-R08 | SEO e metadados consistentes | Escopo proposto | Sem indexação de preview ou oferta fictícia |
| WEB-R09 | Privacidade por padrão | ADR-009, R11 | Nenhum dado comercial privado, endereço de cliente ou pagamento coletado pela vitrine |
| WEB-R10 | Separação de domínios | WEB-ADR-007 proposto | Catálogo não depende do provedor de pedidos |
| WEB-R11 | Conversão mensurável quando aprovada | IMPORTANT | Clique externo não representa pedido confirmado |

Status de catálogo, canais, operação e alegações comerciais dependem de evidências; nenhuma homologação foi presumida.
