---
name: review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue/spec, or the associated Azure DevOps PBI, asked for?). Runs both reviews in parallel sub-agents and reports them side by side. Use when the user wants a two-axis review against standards and spec of a branch, a PR or work-in-progress changes, or asks to \"review since X\"."
argument-hint: "<fixed point> [spec path] [--notes]"
---

Copied from Matt Pocock's `code-review` skill (https://github.com/mattpocock/skills, MIT License, Copyright (c) 2026 Matt Pocock; full text in `LICENSE` next to this file). The changes: step 2 also looks for the associated Azure DevOps PBI, and the findings stay inside the code that the change touches (see _Scope_).

The arguments are: "$ARGUMENTS".

- `--notes`, in any position, turns on the notes outside the PR (see step 5). Without it, the notes are off.
- Of the other words, the first is the fixed point. The rest is an optional spec path.

Two-axis review of the changes since a fixed point the user supplies:

- **Standards**: does the code conform to this repo's documented coding standards?
- **Spec**: does the code faithfully implement the originating issue / spec?

Both axes run as **parallel sub-agents** so they don't pollute each other's context, then this skill aggregates their findings. Start every sub-agent with a fresh context window.

The issue tracker should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

## Process

### 1. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, ask for it.

The diff is `git diff --merge-base <fixed-point>` plus the untracked files (`git ls-files --others --exclude-standard`). List the commits with `git log <fixed-point>..HEAD --oneline`.

The **scope** is the code that the change touches: the hunks of `git diff --merge-base <fixed-point>` plus the untracked files. For a PR, the fixed point is the base branch of the PR, so the scope is the code that the PR adds, changes or removes. A line that the change does not touch is outside the scope, also in a file of the change.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty. A bad ref or empty diff should fail here, not inside two parallel sub-agents.

### 2. Identify the spec source

Look for the originating spec, in this order:

1. Issue references in the commit messages (`#123`, `Closes #45`, GitLab `!67`, etc.), fetched via the workflow in the tracker doc.
2. A path the user passed as an argument.
3. A spec file under `docs/`, `specs/`, or `.scratch/` matching the branch name or feature.
4. The Azure DevOps PBI associated with the change, if `git remote get-url origin` is on `dev.azure.com` or `visualstudio.com`:
   - Get org and project from the remote, as `analyze` does: `https://<org>@dev.azure.com/<org>/<project>/_git/<repo>` or `git@ssh.dev.azure.com:v3/<org>/<project>/<repo>` gives `ORG=https://dev.azure.com/<org>` and `PROJECT=<project>`. Never guess them. If the remote does not show them, ask.
   - Look for work item ids in the commit messages (`AB#15307`, `#15307`) and in the branch name (`15307-fix-istat`, `Ticket-15307`).
   - If you find none, find the PR of the branch: `az repos pr list --source-branch <branch> --status all --org $ORG --project $PROJECT -o json`. Then get its work items: `az repos pr work-item list --id <pr-id> --org $ORG -o json`.
   - Read each work item: `az boards work-item show --id <id> --org $ORG --expand all -o json`. Use Title, Description and AcceptanceCriteria as the spec.
   - If the work item is a Task or a Bug under a PBI, read its parent PBI too (`System.LinkTypes.Hierarchy-Reverse`).
   - If more than one PBI matches, ask the user which one to use.
   - If `az` is not logged in (`az account show` fails), tell the user to run `az login`. Then go to the next item.
5. If nothing is found, ask the user where the spec is. If they say there isn't one, the **Spec** sub-agent will skip and report "no spec available".

### 3. Identify the standards sources

Search the repo for every file that documents how code should be written. When `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists, it must be on the list.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### 4. Spawn both sub-agents in parallel

Issue both sub-agent calls together, in the foreground, and aggregate the reports they return.

Give both sub-agents the scope from step 1 and this rule:

> A finding must point to code in a hunk of the diff. If you see a problem in code that the change does not touch, do not report it as a finding, also when it is in a file of the change. With the notes on, put it in a separate list, "Outside the change", with `path:line` and one line. With the notes off, leave it out. A Spec finding about a missing requirement needs no hunk.

**Standards sub-agent prompt** should include:

- Both diff commands and the commit list.
- The list of standards-source files you found in step 3, **plus the smell baseline from step 3** pasted in full (the sub-agent has no other access to it).
- The brief: "Report, per file/hunk where relevant, (a) every place the diff violates a documented standard: cite the standard (file + the rule); and (b) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls: documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces."

**Spec sub-agent prompt** should include:

- Both diff commands and the commit list.
- The path or fetched contents of the spec.
- The brief: "Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding."

If the spec is missing, skip the Spec sub-agent and note this in the final report.

### 5. Aggregate

Check each finding against the hunks of the diff. Move each finding about code outside the hunks to the notes. With the notes off, delete it.

Present the two reports under `## Standards` and `## Spec` headings, verbatim or lightly cleaned. Do **not** merge or rerank findings, because the two axes are deliberately separate (see _Why two axes_).

End with a one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent.

With `--notes`, add `## Notes outside the PR` after the summary, only if there are any. Merge the "Outside the change" lists of both sub-agents. Write each item as a note, not as a finding: `path:line`, one line, no severity. Do not count the notes in the totals. The notes are not points to close on the PR.

## Scope

The review judges the change, not the codebase. A problem in code that the change does not touch is not a finding of the change, also in a file of the change. Otherwise the PR takes in extra work that nobody asked for. With `--notes`, the problem goes to the notes, so the author can open separate work for it. Without it, the review does not report the problem.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every standard but implements the wrong thing → **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions → **Spec pass, Standards fail.**

Reporting them separately stops one axis from masking the other.
