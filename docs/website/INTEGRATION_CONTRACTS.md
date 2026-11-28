# Integration Contracts — V1 (especificação de planejamento)

Apenas encaminhamento externo; nenhum API token, webhook, sincronização, cálculo de entrega ou pedido processado. Canais aprovados: WhatsApp, iFood, 99Food.
Contrato de resolução: modo ACTIVE + produto/variante liberados (quando CTA contextual) + canal habilitado + destino autorizado e válido => link elegível. CTA geral só em ACTIVE com canal elegível. Caso contrário, sem navegação de compra. Zero: informação; um: direto; dois/três: seletor ordenado. Empates por id estável; prioridade comercial pendente.
WhatsApp: destino comercial confirmado; texto opcional minimizado, escapado e apenas com dados públicos, sem endereço/identificador pessoal. iFood/99Food: link oficial da loja confirmado, não presumir link de SKU; fallback de loja somente validado. Host e path permitidos definidos por evidência de URL real, nunca wildcard irrestrito. Não inventar URLs. Verificar destino, ownership e comportamento mobile antes de habilitar.
Status configurado não prova status real do canal. Falha do provedor não cria confirmação de pedido. Métricas de saída somente se aprovadas, sem afirmar venda.
