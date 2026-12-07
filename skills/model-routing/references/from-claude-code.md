# Delegate to Astra from Claude Code

Claude Code cannot select GPT-6.2 Astra natively; run it through the Codex CLI.

- Use `codex review -c model="gpt-6.2-astra"` with `--uncommitted`, `--base <BRANCH>`, or `--commit <SHA>` for diff review.
- Use `codex exec -m gpt-6.2-astra --sandbox read-only` for design documents or reviews that need a custom brief.
- For review, request a report only; Astra does not edit.
- For code-quality work, use `codex exec -m gpt-6.2-astra --sandbox workspace-write` with the scope, checks, and stopping point, in a worktree no other agent is editing. Review its diff with Opus afterwards.
- If a workflow accepts only Claude models, invoke Codex outside that workflow rather than spending Opus on a passthrough wrapper. Label the handoff `codex:<task>`.
- Give long runs a timeout or run them in the background and wait for their report.
