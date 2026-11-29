# Data Model — contratos de planejamento, sem banco

PublicProduct: id estável, slug único, categoria, nome aprovado, descrição pública, assets autorizados, variantes.
PublicVariant: SKU preservado, productId, volume nominal homologado, status de publicação, preço público opcional somente mediante aprovação específica, composição pública e alergênicos confirmados quando aplicável. Sem receitas, gramagens ou custos.
Channel: id enum whatsapp/ifood/99food, label, enabled, priority, destination HTTPS autorizado, referência de verificação sem informação restrita.
LaunchMode: PREVIEW / PRE_LAUNCH / ACTIVE. Default não comercial; valores inválidos rejeitados. Estado ACTIVE não equivale a disponibilidade real de cada marketplace.
PublicRelease: versão, conjunto de conteúdo aprovado, modo e configuração validada. Não incluir evidência privada no bundle.
Sem banco de dados V1. Dados privados não entram em repositório público nem em build; exportação manual revisada, allowlist. IDs originais devem ser reconciliados antes de publicar; fixtures sintéticas identificadas como tal.

## Contrato implementado por WEB-IMP-003

O bootstrap tipa esses conceitos com schemas Zod estritos e rejeita campos desconhecidos. As categorias de domínio são `AUTHORIAL` (Autorais), `PURE` (Puro), `MY_WAY` (My Way) e `TOGETHER` (Together); são valores de contrato e não uma lista de produtos. IDs e SKUs são preservados como identificadores independentes, não derivados de nome ou slug. Slugs são normalizados para comparação; colisões após normalização invalidam o catálogo.

Cada variante vincula `productId`, SKU e volume nominal a uma evidência de homologação com estado `PENDING`, `APPROVED` ou `REVOKED`. Uma variante publicada exige evidência aprovada e escopo idêntico. Produtos publicados precisam declarar composição e alergênicos como `CONFIRMED`; uma lista vazia só expressa confirmação de ausência quando esse estado foi informado. Campo omitido e estado `UNKNOWN` permanecem distintos. Nenhuma homologação, SKU, composição, preço ou produto real foi criado neste incremento; os registros positivos são fixtures exclusivos dos testes.

`PREVIEW` aceita somente conteúdo classificado como sintético e não produz canais ou ações. `PRE_LAUNCH` projeta catálogo e canais vazios. `ACTIVE` exige autorizações de conteúdo e operação com estado, ID e versão correspondentes, ao menos uma variante publicada e homologada e ao menos um canal elegível. Ausência, revogação ou divergência bloqueia a projeção. Os objetos de autorização são contratos estruturais; suas referências e hashes não autenticam aprovação humana nem substituem revisão externa.

A projeção pública enumera explicitamente produto, variante e asset autorizados; não espalha o objeto de entrada. Um asset só é projetado quando path e SHA-256 coincidem tanto com a allowlist quanto com a autorização de conteúdo. A allowlist efetiva e a configuração de canais continuam vazias. Seleção de slug opera apenas sobre essa projeção; variantes múltiplas exigem seleção explícita e SKU ausente, alheio ou revogado resulta em not-found sem fallback.
