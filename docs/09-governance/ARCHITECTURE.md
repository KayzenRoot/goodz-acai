# Arquitetura operacional e de gestão

Este documento descreve a arquitetura de negócio/operação existente. Não define arquitetura de site, aplicação ou software.

## Fluxo físico
Recebimento → estoque seco/congelado/refrigerado → higienização de frutas → preparo limpo → montagem sob pedido → conferência → expedição → entrega.

Fluxos de utensílios sujos e resíduos devem ser separados por rota ou horário. Entregadores aguardam fora da área de manipulação. Se houver compartilhamento de imóvel com a pastelaria, a separação física/temporal, ventilação e contato cruzado precisam de avaliação local.

## Camadas de gestão documental
- **Supply / Compras:** fornecedores, cotações, rendimento, degustação, homologação e compras.
- **Products / Fichas:** insumos, embalagens, receitas, My Way, fichas, combos, alergênicos e montagem.
- **Finance:** custos, preços por canal, mix, cenários, custos fixos, investimento, projeção, DRE e caixa.
- **Operations:** fornecedores de equipamentos, catálogo, cotações, patrimônio, orçamento, capacidade, energia, manutenção, limites, temperaturas e implantação.
- **Quality / Manual:** MBP, MOP, POPs, formulários, treinamento e evidências.

## Integração existente
GOODZ Management v1.0 reúne as fontes em uma planilha integrada. A própria documentação informa que transferências entre sistemas externos continuam manuais/controladas; não há sincronização com bancos, iFood ou serviços externos.

## Fonte de verdade
As planilhas originais e a versão Management são preservadas. O Management substitui espelhos por vínculos internos em várias abas; a planilha não elimina a necessidade de validar os dados de origem.

## Limite
Não criar diagrama, requisito ou arquitetura de site nesta fase.
