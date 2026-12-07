---
name: pr-prep
description: Shape a change so a skeptical reviewer can approve it quickly. Use when planning a refactor or multi-file change, before requesting review or filing a PR, or when a diff is large, mixes concerns, or needs splitting into a stack.
---

# PR prep

A **reviewable** PR has one concern, fits the size budget, follows the code around it, and carries its own evidence. Assume a reviewer who is skeptical of the author and of AI-written code. Publishing stays with the `file-pr` skill.

Before code exists, start at step 2 with the intended concerns and estimated counts, then run step 1 on each PR as it is built.

## Steps

1. **Measure.** Resolve `scripts/diff-split` relative to this skill's installed directory and invoke its absolute path from the target repository: `diff-split <base>`, adding `-- <pathspec>` to measure one planned PR. Pass `--test-regex` or `--other-regex` when the repository's test or generated paths differ from the defaults. _Changed lines_ means added plus removed, in the `source` row. Done when you have the source, test, and other counts for the branch against its real target base, with uncommitted work that belongs to the change committed and anything else reported.

2. **Find the concerns.** Name every concern in the diff in one sentence each, and label it:
   - _refactor_: moves, renames, and extractions with identical observable behaviour. Existing test assertions stay untouched; an edited or deleted assertion marks a _behaviour_ concern.
   - _behaviour_: anything a user, caller, log reader, or test can observe differently.
   - _restore_: a change that was reverted earlier. Find these with `git log -i --grep=revert -- <changed paths>`. Record who reverted it and why, and ask the user when the history is silent.

   Revert stray hunks (drive-by formatting, unrelated fixes) or give them their own concern. Done when every hunk belongs to exactly one named concern and every changed path's history has been searched for reverts.

3. **Fit the budget.** A **reviewable** PR carries one concern and at most about 300 changed source lines, with tests on top. A budget recorded in the repository's `AGENTS.md` or PR template replaces this default. Over budget, or more than one concern: propose a **stack**, an ordered list of PRs, each with its concern, label, and measured source count. Refactors land before the behaviour changes that build on them; each _restore_ gets its own PR saying why it is safe now. A single concern that cannot shrink (a mechanical rename, generated code) states the command that produced it, so the reviewer can rerun it instead of reading it. Done when the diff is already one reviewable PR, or the user has accepted a stack in which every PR is reviewable.

4. **Pre-agree large shapes.** When the stack has three or more PRs, or touches code other people own, draft a three-line message for the user to send the reviewer before any PR goes up: the problem, the planned stack, and what stays unchanged. Done when the draft is in front of the user.

5. **Match the house style.** Name the existing sibling file each new file is modelled on. Keep a new class, layer, or file only when it removes more lines or branches than it adds; a pattern new to the repository goes in its own PR with its reason. Done when each new file names its sibling and each new abstraction names what it removed.

6. **Self-review as the reviewer.** Read the full diff line by line, as if a stranger wrote it. Simplify any line you cannot justify in one sentence. For each line that stays non-obvious, draft an inline PR comment for `leaving-pr-comments`, to post only with authorization. Done when every changed line is either obvious or has a drafted comment.

7. **Prove it on the real surface.** Exercise the changed path the way users reach it (a real request, CLI command, UI flow, or job run) and capture the commands and output. A model's review is input for you, never evidence for the reviewer. Done when the main changed path has captured evidence, or the user has accepted its named gap.

8. **Draft the review block.** Write a **review block** for `file-pr` to place directly under its problem statement, inside the repository's template: the concern in one sentence; the source, test, and other line table; behaviour changed and unchanged; evidence. Hand it and the drafted comments to `file-pr`. For a stack, cut one branch per planned PR, each based on the one before; run steps 5–8 on each, measuring against its parent branch, publish one at a time, and mark each "n of m, depends on #x". Done when the block states all four items and every evidence line quotes captured output.
