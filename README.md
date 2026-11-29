# GOODZ AÇAÍ

Repositório público da GOODZ AÇAÍ para Source Pack sanitizado, governança digital, ferramentas de validação e incrementos explicitamente autorizados por Work Order.

> **Status histórico:** Source Pack v1.0 e preservação documental registrados no Checkpoint aprovado.
> **Escopo empresarial:** decisões, planejamento e documentos operacionais permanecem sujeitos às fronteiras pública/privada aprovadas.
> **Escopo digital:** discovery e Visual Lock são documentação aprovada; cada mudança técnica depende de Work Order próprio.

## Identidade aprovada

- **Marca:** GOODZ AÇAÍ
- **Direção:** GOODZ Mood
- **Paleta:** Berry Luxe — roxo `#450B65`, lima `#DFFF51`, creme `#FFF1DD`, ameixa `#25102E`
- **Slogan:** “Bateu vontade? Vai de GOODZ.”
- **Símbolo:** movimento cremoso do açaí
- **Posicionamento:** acessível, público amplo, operação delivery
- **Embalagem-base:** copos transparentes com identidade visual aplicada; tamanhos planejados de 300, 500, 700 e 1.000 ml
- **Pastelaria:** negócio separado; não faz parte do escopo da GOODZ AÇAÍ.

## Instruções para agentes e governança

- [AGENTS.md](AGENTS.md): regras permanentes para Codex e outros agentes.
- [Modelos de governança](docs/09-governance/TEMPLATES.md): Work Orders, ADRs, Evidence Bundles, auditorias e checkpoints.
- [Template de Pull Request](.github/PULL_REQUEST_TEMPLATE.md): revisão de escopo, privacidade, testes e evidências.

## Escopo e estado dos incrementos

As fases de preservação e decisões aprovadas permanecem registros históricos do projeto.

Cada incremento de software ou publicação depende do Work Order versionado aplicável. Consulte o [índice de Work Orders do produto digital](docs/website/work-orders/README.md).

O escopo de cada Work Order é limitado ao que ele autoriza; uma aprovação não se estende automaticamente a incrementos posteriores.

Antes de stage, commit e push, revise localmente cada arquivo, seus bytes e os diffs de todos os commits candidatos. CI executada depois do push não torna seguro enviar conteúdo restrito.
Consulte [Publication Policy](docs/website/PUBLICATION_POLICY.md) e [allowlist](docs/website/PUBLICATION_ALLOWLIST.json).

## Source Pack

| Documento | Finalidade |
|---|---|
| [Project Overview](docs/00-project/PROJECT_OVERVIEW.md) | Visão e estado do projeto |
| [Source Hierarchy](docs/00-project/SOURCE_HIERARCHY.md) | Precedência das fontes |
| [Requirements](docs/00-project/REQUIREMENTS.md) | Requisitos de negócio e operação |
| [Scope](docs/00-project/SCOPE.md) | Limites desta fase |
| [Definition of Done](docs/00-project/DEFINITION_OF_DONE.md) | Critérios de conclusão |
| [Checkpoint](docs/00-project/CHECKPOINT.md) | Estado verificável |
| [Brand Guidelines](docs/01-brand/BRAND_GUIDELINES.md) | Identidade aprovada |
| [Positioning](docs/02-market/POSITIONING.md) | Público e posicionamento |
| [Product Catalog](docs/03-menu/PRODUCT_CATALOG.md) | Linhas, tamanhos e combos |
| [Procurement Policy](docs/04-procurement/PROCUREMENT_POLICY.md) | Compras e homologação |
| [Technical Sheets](docs/04-procurement/TECHNICAL_SHEETS.md) | Fichas e validação de produto |
| [Finance Model](docs/05-finance/FINANCE_MODEL.md) | Estrutura financeira |
| [Operations Plan](docs/06-operations/OPERATIONS_PLAN.md) | Estrutura física e rotina |
| [Food Safety Index](docs/07-food-safety/FOOD_SAFETY_INDEX.md) | MBP, MOP, POPs e formulários |
| [Sanitary Regulations](docs/07-food-safety/SANITARY_REGULATIONS.md) | Referências normativas |
| [Packaging Spec](docs/08-packaging/PACKAGING_SPEC.md) | Copos, adesivos e lacres |
| [Architecture](docs/09-governance/ARCHITECTURE.md) | Fluxo operacional e gestão |
| [Decisions Ledger](docs/09-governance/DECISIONS_LEDGER.md) | Decisões aprovadas e pendentes |
| [Test Plan](docs/09-governance/TEST_PLAN.md) | Verificações documentais |
| [Backlog](docs/09-governance/BACKLOG.md) | Pendências priorizadas |
| [Source Inventory](docs/10-audit/SOURCE_INVENTORY.md) | Arquivos, versões e hashes |
| [Private Archive Manifest](docs/10-audit/PRIVATE_ARCHIVE_MANIFEST.md) | Localização dos originais privados |
| [Public/Private Boundary](docs/10-audit/PUBLIC_PRIVATE_BOUNDARY.md) | Política de publicação |
| [Migration Log](docs/10-audit/MIGRATION_LOG.md) | Histórico de preservação |
| [Open Issues](docs/10-audit/OPEN_ISSUES.md) | Lacunas e homologações pendentes |

## Hierarquia de fontes

1. Checkpoint aprovado e estado Git verificável.
2. Decisions Ledger / ADRs aprovados.
3. Scope e Definition of Done aprovados.
4. Architecture e Requirements aprovados.
5. Arquivos originais e evidências verificáveis.
6. Documentos derivados, pesquisas e resumos.
7. Conversas e hipóteses não homologadas.

Para o produto digital, use o Checkpoint, Decisions Ledger, Scope, Definition of Done, Architecture, Requirements e Security digitais, além do Work Order aplicável. A autorização do Work Order não altera decisões aprovadas nem promove checkpoint.

Nenhuma divergência será resolvida silenciosamente. Valores, receitas, preços, fornecedores e controles operacionais só serão promovidos a verdade aprovada mediante evidência e revisão.

## Segurança e publicação

Este repositório é **público**. Não incluir credenciais, tokens, chaves, dados pessoais, cotações confidenciais, contatos privados, condições negociadas, planilhas financeiras completas, margens internas ou documentos restritos sem sanitização e aprovação.

Os arquivos-fonte sensíveis estão preservados em arquivo privado separado. Consulte [Public/Private Boundary](docs/10-audit/PUBLIC_PRIVATE_BOUNDARY.md) e [Source Inventory](docs/10-audit/SOURCE_INVENTORY.md).

## Princípio de preservação

Originais não são sobrescritos. Duplicatas são identificadas por hash. Materiais sem acesso aos bytes originais são registrados como referência pendente, nunca reconstruídos como se fossem cópias fiéis.

## Estado atual

- Source Pack v1.0 mesclado em `main` pela PR #1.
- Arquivos originais selecionados preservados na Library privada e no repositório GitHub privado; PR privada #1 mesclada.
- CI documental final da PR #1 aprovado: Run #22.
- Código de aplicação e assets públicos exigem Work Order específico, paths/tipos autorizados e os gates de publicação aplicáveis; originais comerciais e conteúdo privado continuam proibidos.
- Nenhuma unidade, produto, fornecedor, embalagem ou processo deve ser considerado homologado apenas por constar na documentação.

## Idioma

Documentação canônica em português brasileiro. Identificadores técnicos e nomes de arquivos podem permanecer em inglês quando isso melhorar a consistência.
