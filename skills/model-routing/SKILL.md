---
name: model-routing
description: Route workflows, subagents, and independent reviews to the right model. Use before delegation or when rerouting failed or stalled work.
license: MIT
---

# Model routing

Choose the model here. The caller's policy decides whether work stays in the current thread or uses a subagent.

## Roster

| model | provider | role |
| --- | --- | --- |
| Opus 5.5 | Anthropic | Default for everything: the coordinating thread, judgment, architecture, product and UI decisions, prose, synthesis, and the hardest tasks. |
| Fable 5.2 | Anthropic | Delegated hands-on code loops with explicit scope and checks: implementation, refactoring, bug fixes, performance work, and repository exploration. |
| GPT-6.2 Astra | OpenAI | Independent code, security, and design review of Claude-authored work; the second `council` seat; and code-quality work when a second strong implementer helps: refactors, simplification, test hardening, and fixes Fable could not land. |
| GPT-6.1 Sol | OpenAI | Cheap, high-volume work with a narrow brief: parallel `swarm` and fan-out workers, bulk exploration, summaries, and mechanical edits. Its output feeds a stronger model or a check; never report it unverified. |

Brief Astra by role. As a reviewer, give it a read-only, report-only brief with a fixed scope. As an implementer, give it explicit scope, the checks to run, and a stopping point. It tends to ask, over-test, and produce long lists, so cap findings and changes to evidence-backed problems. A model never reviews its own work: when Astra wrote the change, Opus reviews it.

## Check availability

Before each delegation batch, run:

```bash
cliproxyapi-util quota --json 2>/dev/null || bun "$HOME/pi-config/cli/cliproxyapi-util.ts" quota --json
```

The `claude` family covers Opus and Fable; `codex` covers Astra and Sol. Treat `unknown` as available until a call fails. If the check fails, route normally.

## Routes

| responsibility | primary | fallback |
| --- | --- | --- |
| coordinating thread, planning, architecture, product/UI/copy, subjective API design | Opus 5.5 | none; ask |
| delegated implementation, refactoring, migrations, tests, reproducible debugging, performance | Fable 5.2 | GPT-6.2 Astra, then Opus 5.5 |
| delegated code-quality work: refactors, simplification, test hardening | Fable 5.2 or GPT-6.2 Astra | the other of the two |
| delegated repository exploration or bounded analysis | Fable 5.2 | Opus 5.5 |
| cheap parallel workers, bulk exploration, summaries, mechanical edits | GPT-6.1 Sol | Fable 5.2 |
| independent code or security review | GPT-6.2 Astra; Opus 5.5 when Astra wrote the change | Opus 5.5 in a fresh context, labeled same-provider |
| independent architecture or design review | GPT-6.2 Astra for Opus work; Opus 5.5 for Fable work | the other of the two |

Keep the current model while failures are concrete and each iteration makes measurable progress. When a Fable loop stalls on a concrete code problem, give Astra one fresh attempt; move to Opus when progress stops again, evidence cannot bound the risk, or the task becomes an architecture or product judgment.

Editing delegates share the current worktree unless isolated. Give one editing agent ownership of a worktree; use isolated worktrees for parallel editors. Ask for a report when the delegate only analyzes or reviews.

## Council defaults

For the `council` skill, use **Opus 5.5 (Anthropic) and GPT-6.2 Astra (OpenAI)** at high reasoning effort where supported. These are model families/versions, not hardcoded API IDs; resolve them through the host's model catalog. Honor user-named members. If a seat is unavailable, report it and ask before substituting rather than silently running a smaller panel. The council skill owns review budgets and reconciliation; this section owns the default roster.

## Cross-harness delegation

Use native model selection when the harness supports it. In Pi, select Astra as `cliproxyapi/gpt-6.2-astra` and Sol as `cliproxyapi/gpt-6.1-sol`. From Claude Code, load [`references/from-claude-code.md`](references/from-claude-code.md).
