---
description: Roda o pipeline adversarial manualmente, ignorando opt-in e throttle
---

Vou disparar o pipeline adversarial sobre o diff atual:

!CLAUDE_ADVERSARIAL_REVIEW=1 bash $HOME/.claude/scripts/adversarial_review.sh < /dev/null
!ls -td $HOME/.claude/logs/adversarial/*/ | head -1 > /tmp/last_adv_log

Agora leia o verdict mais recente e me apresente:

!cat $(cat /tmp/last_adv_log)verdict.json 2>/dev/null

Sintetize:
1. Decisão final (block/pass) e resumo
2. Achados por reviewer (Codex, Gemini, Reversa) — separados
3. Onde os reviewers CONCORDARAM (mesma file+line+category) — alta confiança
4. Onde DISCORDARAM ou apenas um viu — cobertura complementar, vale revisão humana
5. Status de cada reviewer (campo reviewers_ran): quem rodou de verdade vs no-op/falha/cooldown
6. Recomendação concreta de próximos passos (com referências file:line)
