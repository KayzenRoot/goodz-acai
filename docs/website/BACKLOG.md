# Backlog — sequência priorizada V1 (baseline aprovada)

IDs de backlog não são autorizações. Cada incremento exige Work Order versionado, Context Lock, preflight, Evidence Bundle, PR, auditoria, Checkpoint Delta e merge autorizado antes do seguinte. WEB-IMP-001 tem auditoria técnica e aceite do proprietário registrados; fechamento condicionado ao CI, auditoria e aceite do head final, merge e releitura de main. Os incrementos seguintes continuam não autorizados.

| Ordem | ID | Escopo NECESSARY | Dependência | Gate e evidência mínima | Risco inicial |
|---|---|---|---|---|---|
| 0 | GOODZ-WEB-DISCOVERY-001 | Fechar planejamento | Preservação APPROVED | Source Pack auditado, CI, aprovação final, merge | STANDARD |
| 1 | WEB-IMP-001 | Transição de governança, guard e CI | 0 | AC01–AC07 PASS técnico; [delta de fechamento](CHECKPOINT_DELTA-WEB-IMP-001.md); conclusão após integração validada | ELEVATED |
| 2 | WEB-IMP-002 | Bootstrap Next.js e toolchain | 1 | Versões/compatibilidade/licenças, lockfile, instalação limpa, lint/typecheck/unit/build estático e CI | STANDARD |
| 3 | WEB-IMP-003 | Catálogo, lançamento e canais | 2 | Schemas, IDs, 24 combinações modo/canais, entradas inválidas, allowlist, fail-closed e fixtures sintéticas | STANDARD |
| 4 | WEB-IMP-004 | Design System Urban e shell institucional | 3 | Tokens, layout, navegação, acessibilidade, assets autorizados ou placeholders de teste, home/pré-lançamento | STANDARD |
| 5 | WEB-IMP-005 | Cardápio, produto, canais e SEO | 4 | Rotas estáticas, variantes, estados, 404, destino externo simulado, metadados por modo e inspeção de build | STANDARD |
| 6 | WEB-IMP-006 | Regressão integrada e preparação de release | 5 | E2E, acessibilidade manual/automática, benchmark, dependências e bundle; manifesto e verificação negativa; nenhum HIGH/CRITICAL | ELEVATED |
| 7 | WEB-IMP-007 | Preflight Cloudflare e deploy validado | 6 + autorização administrativa | Resolver WEB-ADR-017, plano/domínio/Access; Direct Upload do artefato aprovado, proteção de preview, smoke e recuperação | ELEVATED |
| 8 | WEB-IMP-008 | Conteúdo, publicação e encerramento V1 | 7 + autorização/gates de conteúdo | Publicação institucional autorizada ou ACTIVE somente com operação homologada; evidências no host, DoD e auditoria final | ELEVATED |
| 9 | WEB-ADMIN-001 | Privatização após conclusão | 8 + autorização explícita | Plano, rulesets, CI, acesso, continuidade e recuperação; releitura após mudança | ELEVATED |

Riscos reavaliados no preflight. Contratação, DNS e publicação são ações separadas sujeitas a autorização. Se preview remoto não puder ser protegido, bloquear o gate; preview local não comprova deploy. Decisão aprovada: V1 técnica pode concluir em PRE_LAUNCH autorizado com todos os gates técnicos satisfeitos; ACTIVE permanece bloqueado até homologação comercial, sem alegação de abertura.

IMPORTANT: FUTURE-ANALYTICS, métricas minimizadas somente com aprovação. FUTURE: checkout, pagamentos, carrinho, My Way transacional, gestão de pedidos, integrações, fidelidade, PWA. OUT OF SCOPE: pastelaria, GOODZ Menu/SaaS, arquivos empresariais no site. Terceira cópia independente empresarial permanece pendente.

## Dependência visual aprovada
GOODZ-WEB-VISUAL-LOCK-001 é complemento documental à ordem 0 (PR #5, merge aprovado). [Pacote aprovado](VISUAL_ASSET_MANIFEST.md) e [Visual Lock](VISUAL_LOCK.md) são referência para WEB-IMP-004/005/006, sem liberar publicação dos arquivos. WEB-IMP-001 implementou o guard e a allowlist vazia sem importar o ZIP; efetivação após fechamento validado. WEB-IMP-002 e seguintes permanecem não autorizados.
