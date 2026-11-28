# Deployment — proposta e gates

Nenhum deploy neste Work Order. Escolher host que permita uso comercial, preview protegido, HTTPS, deploy via Git/artefato, rollback, headers, custo previsível e integração com repo público e privado. Domínio e orçamento pendentes. Não presumir plano gratuito comercial.
Estados: PREVIEW protegido (não basta noindex), PRE_LAUNCH público institucional e ACTIVE após aprovação técnica e operacional. Build/config padrão não comercial. Publicação ativa exige catálogo e canais liberados, condições comerciais, validação legal/operacional e autorização. Rollback para release anterior compatível ou rebuild não comercial; testar cache/CDN e remoção de CTA.
CI: aproveitar workflow documental atual; antes do código, adaptar guard para assets explicitamente autorizados e acrescentar checks de aplicação. Não reduzir segurança. Sem segredos no CI público, sem acessar arquivo privado.
Após conclusão do site, privatização em ação administrativa própria: verificar clones/forks já públicos, dependências de hospedagem, GitHub Pages, quota Actions, plano/rulesets e proteções efetivas, acesso do executor, rollback e continuidade do domínio. Confirmar e validar após a troca. Não mudar visibilidade nem contratar agora.
Referências oficiais: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility e https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository.

## Comparativo de hospedagem (WEB-ADR-015 pendente)
- Cloudflare Pages: candidato preferencial para export estático; documentação prevê Next.js estático, integração com repositórios públicos/privados, rollback e headers. Plano Free candidato sujeito a termos comerciais, limites vigentes e confirmação de conta. Previews são públicos por padrão; configurar Access antes de gerar preview remoto e testar aliases/URLs imutáveis, sem confiar em noindex. Avaliar Workers/OpenNext somente em fase futura que exija runtime.
- Vercel Pro: alternativa com integração nativa Next.js e caminho futuro para runtime; Hobby é pessoal/não comercial, não elegível para GOODZ comercial. Pro/Enterprise, custos e escopo da proteção precisam de aprovação. Não contratar.
- Netlify: alternativa estática com planos por créditos; confirmar uso comercial, limites e proteção de previews no plano escolhido. Não assumir custo zero.
- GitHub Pages não é opção recomendada para site comercial e não resolve preview protegido; GitHub permanece fonte/CI.

Proposta de pipeline: instalação congelada > lint/typecheck > unit > build Next export > inspeção de artefato > E2E > benchmark > aprovação do deploy > smoke test. CI público sem credenciais de deploy em PR não confiável; deploy somente a partir de referência aprovada, permissões mínimas e ambiente autorizado. Desabilitar deploy automático irrestrito; nenhum push em main deve ativar venda por si só. Alterações de modo e canais são releases explícitos; rollback deve respeitar gates vigentes, nunca restaurar canal revogado.

Referências oficiais:
https://developers.cloudflare.com/pages/framework-guides/nextjs/deploy-a-static-nextjs-site/
https://developers.cloudflare.com/pages/get-started/git-integration/
https://developers.cloudflare.com/pages/configuration/preview-deployments/
https://developers.cloudflare.com/pages/configuration/rollbacks/
https://vercel.com/docs/plans/hobby
https://vercel.com/docs/deployment-protection
https://docs.netlify.com/manage/accounts-and-billing/billing/billing-for-credit-based-plans/credit-based-pricing-plans/
