# GOODZ-WEB-DISCOVERY-001 — Work Order

Risk: STANDARD (documentação). Direção aprovada em 28/11/2026; especificação final pendente.
OBJECTIVE: definir produto digital V1 evolutivo, multicanal e Source Pack específico.
CONTEXT: GOODZ-REPO-PRESERVATION-001 APPROVED; bases e fingerprints no Context Lock.
SCOPE / OUT OF SCOPE: [Scope](SCOPE.md).
FILES/SOURCES TO READ: [Context Lock](CONTEXT_LOCK.md), [AGENTS](../../AGENTS.md), fontes empresariais e privadas autorizadas somente leitura.
REQUIREMENTS: [requisitos propostos](REQUIREMENTS.md).
ARCHITECTURE RULES: simplicidade, separação de UI, catálogo, canais; contratos de domínio antes de tecnologia; nenhuma infraestrutura antecipada.
CONSTRAINTS: preservar marca, IDs e decisões; não expor originais, nem publicar conteúdo não homologado; PR obrigatória, sem merge sem autorização.
ACCEPTANCE CRITERIA: Source Pack completo, rastreabilidade, decisões e pendências explícitas, definição de V1 e gates operacionais, ausência de dados privados, plano de testes e deploy futuro.
TESTS: validar links, referências, status de decisões, classificação, ausência de código/segredos/arquivos restritos; executar validador documental, sintaxe Python e diff check no CI.
DELIVERABLES: Source Pack, Context Lock, PR, Evidence Bundle e Checkpoint Delta proposto.
REVIEW FORMAT: PT-BR; base/head, arquivos, critérios, testes, riscos, findings e veredito.
STOP CONDITION: não iniciar implementação, publicar site ou promover checkpoint sem auditoria e aprovação. Continuar discovery na mesma PR até completar documentos e decisões necessárias.
