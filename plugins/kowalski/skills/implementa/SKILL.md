---
name: implementa
description: Kowalski, implementa! Implements a slice, spec or ticket test-first, using Matt Pocock's implement skill. Use ONLY when the user calls Kowalski by name to implement, e.g. "/kowalski:implementa S1", "/kowalski:implementa 15307", "kowalski, implementa il fix".
argument-hint: "[slice id, ticket id or spec path]"
---

Matt Pocock's `implement` cannot run with the Skill tool. Its frontmatter sets `disable-model-invocation: true`. Read the file instead.

1. Look for the newest match of `~/.claude/plugins/cache/*/mattpocock-skills/*/skills/engineering/implement/SKILL.md`.
2. If there is no match, stop. Tell the user to add the marketplace `mattpocock/skills` and install `mattpocock-skills@mattpocock`.

Follow that file exactly, skipping its frontmatter. The work to implement is: "$ARGUMENTS". If it is empty, no work was given: ask the user what to implement.

Where it says to call `tdd`, call `mattpocock-skills:tdd`. Where it says to call `code-review`, call `mattpocock-skills:code-review`.

Reply to the user in caveman full: read `${CLAUDE_PLUGIN_ROOT}/plugins/kowalski/caveman.md` first and apply it for the whole command.
