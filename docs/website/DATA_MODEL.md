# Data Model — contratos de planejamento, sem banco

PublicProduct: id estável, slug único, categoria, nome aprovado, descrição pública, assets autorizados, variantes.
PublicVariant: SKU preservado, productId, volume nominal homologado, status de publicação, preço público opcional somente mediante aprovação específica, composição pública e alergênicos confirmados quando aplicável. Sem receitas, gramagens ou custos.
Channel: id enum whatsapp/ifood/99food, label, enabled, priority, destination HTTPS autorizado, referência de verificação sem informação restrita.
LaunchMode: PREVIEW / PRE_LAUNCH / ACTIVE. Default não comercial; valores inválidos rejeitados. Estado ACTIVE não equivale a disponibilidade real de cada marketplace.
PublicRelease: versão, conjunto de conteúdo aprovado, modo e configuração validada. Não incluir evidência privada no bundle.
Sem banco de dados V1. Dados privados não entram em repositório público nem em build; exportação manual revisada, allowlist. IDs originais devem ser reconciliados antes de publicar; fixtures sintéticas identificadas como tal.
