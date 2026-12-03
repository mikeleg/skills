---
name: implementa
description: Kowalski, implementa! Implements a slice, spec or ticket test-first, using Matt Pocock's implement skill. Use ONLY when the user calls Kowalski by name to implement, e.g. "/kowalski:implementa S1", "/kowalski:implementa 15307", "kowalski, implementa il fix".
argument-hint: "[slice id, ticket id or spec path]"
---

Matt Pocock's `implement` cannot run with the Skill tool. Its frontmatter sets `disable-model-invocation: true`. Read the file instead.

1. Look for the newest match of `~/.claude/plugins/cache/*/mattpocock-skills/*/skills/engineering/implement/SKILL.md`.
2. If there is no match, stop. Tell the user to add the marketplace `mattpocock/skills` and install `mattpocock-skills@mattpocock`.

The work to implement is: "$ARGUMENTS". If it is empty, no work was given: ask the user what to implement.

Split the steps of that file between the main thread and one subagent.

In the main thread, do the steps that need the user. A subagent cannot ask the user.

- If the work is a ticket reference, fetch the ticket. State its title. If the reference is ambiguous, ask the user.
- Propose the seams under test to the user. `mattpocock-skills:tdd` tests only at seams that the user confirmed. Wait for the confirmation.
- Run `git rev-parse HEAD`. The result is the fixed point for `mattpocock-skills:code-review`.

Do not write or change code in the main thread. Start one subagent with the Agent tool. Give the subagent all the other steps of that file. Put these items in the prompt of the subagent:

- The full path of that file, and the instruction to follow it exactly, skipping its frontmatter.
- The work to implement. For a ticket, include its title and its text.
- The skill names: `mattpocock-skills:tdd` for `tdd`, and `mattpocock-skills:code-review` for `code-review`.
- The confirmed seams, as the pre-agreed seams of `tdd`.
- The fixed point, as the commit that `code-review` reviews from.
- The instruction to work in the current checkout, on the current branch.

Do not set `isolation` on the Agent call. That file commits the work to the current branch. An isolated worktree puts the commits on a different branch.

When the subagent finishes, verify its work in the main thread. Compare its report with the steps of that file. Run `git status` and `git log` to confirm the commit. Tell the user each step that failed or that the subagent skipped. Send each fix to a subagent.

Reply to the user in caveman full: read `${CLAUDE_PLUGIN_ROOT}/plugins/kowalski/caveman.md` first and apply it for the whole command.
