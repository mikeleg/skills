---
name: implementa
description: Kowalski, implementa! Implements a slice, spec or ticket test-first, using Matt Pocock's implement skill and the reuse rules of the ponytail skill, then reviews it with the review skill. Use ONLY when the user calls Kowalski by name to implement, e.g. "/kowalski:implementa S1", "/kowalski:implementa 15307", "kowalski, implementa il fix".
argument-hint: "[slice id, ticket id, PBI id or spec path]"
---

Matt Pocock's `implement` cannot run with the Skill tool. Its frontmatter sets `disable-model-invocation: true`. Read the file instead.

1. Look for the newest match of `~/.claude/plugins/cache/*/mattpocock-skills/*/skills/engineering/implement/SKILL.md`.
2. If there is no match, stop. Tell the user to add the marketplace `mattpocock/skills` and install `mattpocock-skills@mattpocock`.

The code also follows the `ponytail` skill of DietrichGebert: reuse before you write, and the smallest complete change.

1. Look for the newest match of `~/.claude/plugins/cache/*/ponytail/*/skills/ponytail/SKILL.md`.
2. If there is no match, tell the user to run `/plugin marketplace add DietrichGebert/ponytail`, then `/plugin install ponytail@ponytail`. Ask if you continue without it. Wait for the answer.

The work to implement is: "$ARGUMENTS". If it is empty, no work was given: ask the user what to implement.

Split the steps of that file between the main thread and subagents. The review of that file uses the `review` skill of this repo, not `code-review`.

In the main thread, do the steps that need the user. A subagent cannot ask the user.

- If the work is an Azure DevOps work item id, read the work item from Azure DevOps. The work item holds the spec to implement. It is an Azure DevOps id when the work is a number and `git remote get-url origin` is on `dev.azure.com` or `visualstudio.com`.
  1. Get org and project from the remote, as `analyze` does: `ORG=https://dev.azure.com/<org>` and `PROJECT=<project>`. Never guess them. If the remote does not show them, ask the user.
  2. Run `az boards work-item show --id <id> --org $ORG --expand all -o json`. Read Title, Description and AcceptanceCriteria. For a Bug, also read ReproSteps.
  3. Read the comments: REST `GET $ORG/$PROJECT/_apis/wit/workItems/<id>/comments?api-version=7.1-preview.4`. They can change the spec.
  4. If the work item is a Task, also read its parent PBI (`System.LinkTypes.Hierarchy-Reverse`).
  5. If the work item has no Description and no AcceptanceCriteria, stop. Tell the user that the PBI has no spec to implement.
  6. If `az account show` fails, stop. Tell the user to run `az login`.
  7. State the title of the work item.
- If the work is another ticket reference, fetch the ticket. State its title. If the reference is ambiguous, ask the user.
- Propose the seams under test to the user. `mattpocock-skills:tdd` tests only at seams that the user confirmed. Wait for the confirmation.
- Run `git rev-parse HEAD`. The result is the fixed point for the review.

Do not write or change code in the main thread. Start one subagent with the Agent tool. Give the subagent the steps of that file up to the commit. Put these items in the prompt of the subagent:

- The full path of that file, and the instruction to follow it exactly, skipping its frontmatter.
- The instruction to stop after the commit. The review is not part of its work.
- The work to implement. For a ticket, include its title and its text. For an Azure DevOps work item, include its title, Description, AcceptanceCriteria, ReproSteps and comments, and the parent PBI if you read it. Tell the subagent that this text is the spec. It must not look for the spec in the tracker again.
- The skill name `mattpocock-skills:tdd` for `tdd`.
- The full path of the `ponytail` file, if you found it, and the instruction to apply it at level `full` to all the code it writes.
- The precedence: `tdd` decides the tests, at the confirmed seams. `ponytail` decides the production code. Where `ponytail` asks for fewer tests than `tdd`, `tdd` wins.
- The confirmed seams, as the pre-agreed seams of `tdd`.
- The instruction to work in the current checkout, on the current branch.

Do not set `isolation` on the Agent call. That file commits the work to the current branch. An isolated worktree puts the commits on a different branch.

When the subagent finishes, verify its work in the main thread. Compare its report with the steps of that file. Run `git status` and `git log` to confirm the commit. Tell the user each step that failed or that the subagent skipped.

Then do the review in the main thread:

1. Read `${CLAUDE_PLUGIN_ROOT}/skills/development/review/SKILL.md` and follow it exactly, skipping its frontmatter.
2. In that file, ARGUMENTS stands for the fixed point.
3. If the work is a ticket, an Azure DevOps work item or a spec path, use it as the spec of its step 2. For a work item, use the text you read. Otherwise, find the spec as its step 2 says.
4. Show its report to the user.

Send each fix to a subagent. Give it the `ponytail` file and the precedence too. The subagent commits each fix on top of the work. Do not set `isolation` on that Agent call.
