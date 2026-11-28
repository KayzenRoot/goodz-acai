# GOODZ-WEB-DISCOVERY-001 — Work Order

Risk: STANDARD (documentação; implementação futura será classificada por risco).
OBJECTIVE: definir V1 evolutiva, multicanal e Source Pack.
CONTEXT: preservação APPROVED; decisões e bases em Context Lock.
SCOPE / OUT OF SCOPE: [Scope](SCOPE.md).
FILES/SOURCES TO READ: [Context Lock](CONTEXT_LOCK.md), [AGENTS](../../AGENTS.md) e fontes empresariais autorizadas.
REQUIREMENTS: [Requirements](REQUIREMENTS.md).
ARCHITECTURE RULES: Next.js + React + TypeScript, App Router, modo estático, toolchain e direção Cloudflare Pages e Direct Upload aprovados; direção visual GOODZ Urban aprovada; módulos simples, catálogo desacoplado de canais, sem backend antecipado.
CONSTRAINTS: UX, Design System e publicação fail-closed aprovados; repo público durante desenvolvimento; arquivo privado separado; privatização futura não apaga exposição anterior; não publicar dados não homologados; PR obrigatória.
ACCEPTANCE CRITERIA: [Definition of Done](DEFINITION_OF_DONE.md).
TESTS: [Test/Benchmark Plan](TEST_BENCHMARK_PLAN.md); validar documentação, links, rastreabilidade, ausência de material restrito e CI.
DELIVERABLES: Source Pack, Context Lock, PR, Evidence Bundle e Checkpoint Delta proposto.
REVIEW FORMAT: PT-BR; base/head, arquivos, critérios, comandos, testes, riscos, findings e veredito.
STOP CONDITION: concluir auditoria na PR #4 e solicitar aceite final do pacote e autorização de merge; não implementar, contratar, publicar, alterar visibilidade ou promover checkpoint antes dessa aprovação. Não gerar próximo Work Order executável até D08.
