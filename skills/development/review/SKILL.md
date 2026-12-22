---
name: review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) along three axes: Correctness (bugs, security, data loss, scale, missing tests), Standards (does the code follow this repo's documented coding standards?) and Spec (does the code match what the originating issue/spec, or the associated Azure DevOps PBI, asked for?). Runs the three reviews in parallel sub-agents and reports them side by side, with numbered findings and a verdict. Use when the user wants a review of a branch, a PR or work-in-progress changes against correctness, standards and spec, or asks to \"review since X\"."
argument-hint: "<fixed point> [spec path] [--notes]"
---

Copied from Matt Pocock's `code-review` skill (https://github.com/mattpocock/skills, MIT License, Copyright (c) 2026 Matt Pocock; full text in `THIRD_PARTY_NOTICES.md` at the repo root). The changes: step 2 also looks for the associated Azure DevOps PBI, and the findings stay inside the code that the change touches or breaks (see _Scope_). The Correctness axis, the finding rules of step 4 and the output format of step 5 come from the `ponytail-review` skill of DietrichGebert (https://github.com/DietrichGebert/ponytail, MIT License, Copyright (c) 2026 DietrichGebert; full text in `THIRD_PARTY_NOTICES.md` at the repo root).

The arguments are: "$ARGUMENTS".

- `--notes`, in any position, turns on the notes outside the PR (see step 5). Without it, the notes are off.
- Of the other words, the first is the fixed point. The rest is an optional spec path.

Three-axis review of the changes since a fixed point the user supplies:

- **Correctness**: is the logic right, is it safe, does it hold at the expected load, is risky code tested?
- **Standards**: does the code conform to this repo's documented coding standards?
- **Spec**: does the code faithfully implement the originating issue / spec?

All three axes run as **parallel sub-agents** so they don't pollute each other's context, then this skill aggregates their findings. Start every sub-agent with a fresh context window.

The issue tracker should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

## Process

### 1. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, ask for it.

The diff is `git diff --merge-base <fixed-point>` plus the untracked files (`git ls-files --others --exclude-standard`). List the commits with `git log <fixed-point>..HEAD --oneline`.

The **scope** is the code that the change touches: the hunks of `git diff --merge-base <fixed-point>` plus the untracked files. For a PR, the fixed point is the base branch of the PR, so the scope is the code that the PR adds, changes or removes. A line that the change does not touch is outside the scope, also in a file of the change.

The scope also holds the code that the change **breaks**: a caller of a function whose signature, return value or behavior the change alters. A problem there comes from the change, so it is a finding of the change.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and the diff is non-empty. A bad ref or empty diff should fail here, not inside the parallel sub-agents.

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

### 3b. Find the expected load

For the Correctness axis, find the expected load in the repo (README, deploy config): one person running a script, or many users and processes at once. If the repo does not say, choose the most likely load and mark it as an assumption.

### 4. Spawn the three sub-agents in parallel

Issue the three sub-agent calls together, in the foreground, and aggregate the reports they return.

Give each sub-agent the scope from step 1 and these rules:

> **Scope.** A finding must point to code in a hunk of the diff, or to code that the change breaks (a caller of a changed function). If you see a problem in code that the change does not touch and does not break, do not report it as a finding, also when it is in a file of the change. With the notes on, put it in a separate list, "Outside the change", with `path:line` and one line. With the notes off, leave it out. A Spec finding about a missing requirement needs no hunk.
>
> **Concrete case.** Every finding needs a concrete case: "this input or situation gives this wrong result", or "this hunk breaks this rule". No case, no finding.
>
> **Check before you report.** Read the lines again. Confirm that the caller exists, that the value can really be empty, that the code really is unused.
>
> **Shortcuts.** A `shortcut:` comment that names its limit is a decision, not a finding. Report it only if the expected load already crosses that limit.
>
> **No taste.** No style preferences, no "consider", no vague worries.
>
> **Format.** For each finding give: a short title, `path:line`, the problem with its concrete case, the smallest fix that works (prefer a fix that deletes code), and its group: **Must fix**, **Should fix** or **Nice to have**.

The groups:

- **Must fix**: a bug, a security hole, data loss, a break at the expected load, a hard violation of a documented standard, a missing or wrong requirement.
- **Should fix**: risky logic without a test, real slowness, a baseline smell with a real cost, scope creep.
- **Nice to have**: small speed-ups, shorter forms.

**Correctness sub-agent prompt** should include:

- Both diff commands and the commit list.
- The expected load from step 3b, and whether it is an assumption.
- The brief: "Read the diff, then the code it touches: the callers of every changed function, the functions it calls, the tests. When a signature, return value or behavior changes, grep every caller. Report: (a) bugs: wrong results, crashes, missed edge cases (empty, zero, last item, rounding, time zones), callers that the change breaks; at every limit, try the values just below and just above it; (b) risks: injection, weak randomness, secrets, missing checks on user input, swallowed errors, writes in the wrong order, no transaction; (c) scale problems at the expected load: check-then-write races, the same work in every process, lists or memory that only grow, a query per item, O(n^2) on big input; (d) risky new logic (a branch, a parser, money, security, data writes, a bug fix) with no test that fails when it breaks. One good test, not coverage."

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

Check each finding against the scope. Move each finding about code outside the hunks, and not broken by the change, to the notes. With the notes off, delete it. Delete each finding without a concrete case.

Start with `What this change does:` in two or three sentences.

Present the three reports under `## Correctness`, `## Standards` and `## Spec` headings. Inside each axis, group the findings under **Must fix**, **Should fix** and **Nice to have**, and skip empty groups. Do **not** merge findings across axes or rerank them across axes, because the axes are deliberately separate (see _Why three axes_).

Number the findings across the whole report, so the user can say "fix 2 and 5". Write each finding with its title, `path:line`, the problem with its concrete case, and the fix. Use plain words: the reader may never have seen this code.

End with:

- A one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent.
- `Verdict: Ship.` if there is no **Must fix**, or `Verdict: fix <numbers> first.` with the numbers of the **Must fix** findings.
- `Not checked:` in one line, if something mattered and you could not check it. Include the expected load if it was an assumption.

With `--notes`, add `## Notes outside the PR` after the summary, only if there are any. Merge the "Outside the change" lists of the sub-agents. Write each item as a note, not as a finding: `path:line`, one line, no severity. Do not count the notes in the totals. The notes are not points to close on the PR.

## Scope

The review judges the change, not the codebase. A problem in code that the change does not touch and does not break is not a finding of the change, also in a file of the change. A caller that the change breaks is a finding, because the change causes the problem. Otherwise the PR takes in extra work that nobody asked for. With `--notes`, the problem goes to the notes, so the author can open separate work for it. Without it, the review does not report the problem.

## Why three axes

A change can pass one axis and fail another:

- Code that follows every standard but implements the wrong thing → **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions → **Spec pass, Standards fail.**
- Code that follows the conventions and the spec but crashes on an empty list → **Standards and Spec pass, Correctness fail.**

Reporting them separately stops one axis from masking another.
