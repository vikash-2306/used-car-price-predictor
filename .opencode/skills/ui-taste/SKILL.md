---
name: ui-taste
description: Anti-AI-slop UI workflow. Layout/hierarchy/polish playbooks; no generic shadcn/ui boilerplate. Installed from https://uizze.sh; lives at .agents/skills/ui-taste/.
---

# UI Taste Skill (project wrapper)

This project uses Uizze's **ui-taste** skill to prevent generic AI-generated UI slop.

The full skill is installed at:
`.agents/skills/ui-taste/SKILL.md` (26 files: playbooks, references, scripts)

## Project-specific UI Taste Rules (enforced in AGENTS.md §2 rule #11)

1. Before writing any frontend component, read `.agents/skills/ui-taste/SKILL.md` and follow its layout/hierarchy/polish playbooks.
2. Do NOT use generic AI-generated patterns: no default shadcn/ui boilerplate, no uniform rounded cards, no purple gradients, no "hero section + 3 feature cards" template.
3. Every screen must have a clear visual hierarchy: one primary action, one secondary action, muted supporting text.
4. After building a component, run the ui-taste visual review workflow (if available) and fix any flagged issues before finishing.
5. When the ui-taste skill conflicts with existing Tailwind utility classes, ui-taste takes precedence for layout/spacing/typography decisions.

## Verification

Confirm the skill is installed:

```bash
npx skills list | grep ui-taste
```

or check that `.agents/skills/ui-taste/SKILL.md` exists.

## Referenced playbooks (load as needed)

- `reference/new-work.md` — new interface or major redesign
- `reference/operate.md` — product or dashboard work
- `reference/polish.md` — refinement and polish
- `reference/distill.md` — simplification
- `reference/audit.md` — explicit web audit (read-only unless fixes requested)
- `reference/craft.md` — implementation after direction is settled
- `reference/anti-slop-craft.md` — visual consistency
- `references/uizze-visual-verification.md` — save captures/tested states/source hashes

## Output format (per agent)

When done with frontend UI work, report:
- Files changed
- Which ui-taste playbook(s) were applied
- Any flagged issues from visual review and how they were fixed
- Any new npm dependency added
