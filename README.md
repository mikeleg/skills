# skills

Agent skills and Claude Code mods by mikeleg. The skills cover the path from an idea to committed code, plus a few work and content chores. The mods change Claude Code itself.

- [Install](#install)
- [How the development skills fit together](#how-the-development-skills-fit-together)
- [Skills](#skills)
- [Agents](#agents)
- [Mods](#mods)
- [Repository layout](#repository-layout)
- [Contributing and releasing](#contributing-and-releasing)

## Install

### Claude Code plugin

```
/plugin marketplace add mikeleg/skills
/plugin install mikeleg-skills@mikeleg
```

This installs every skill. Installed as a plugin, the skills are namespaced: `/mikeleg-skills:shape-it`, `/mikeleg-skills:estimate` and so on. Claude also picks them up on its own when the request matches their description.

To get a new version:

```
/plugin marketplace update mikeleg
```

### skills.sh

Works with Claude Code and the other agents [skills.sh](https://skills.sh) supports.

```bash
npx skills add mikeleg/skills                    # all skills
npx skills add mikeleg/skills --skill shape-it   # a single skill
```

### Agents and mods

Each agent and each mod is its own plugin in the same marketplace. At the prompt of a Claude Code terminal session:

```
/plugin install kowalski --marketplace mikeleg/skills
/plugin install cruscotto --marketplace mikeleg/skills
```

Or from a shell:

```bash
claude plugin install kowalski --marketplace mikeleg/skills
claude plugin install cruscotto --marketplace mikeleg/skills
```

## How the development skills fit together

```
workspace-setup                      the repo
  ↓
shape-it                             the map
  ↓
/to-spec  →  /to-tickets             the spec and the tickets
  ↓
estimate (optional)                  the hours
  ↓
/mattpocock-skills:implement         one ticket
  ↓
/mattpocock-skills:tdd (bug?)        one fix
```

1. `workspace-setup` prepares the repo and `CLAUDE.md` once per project.
2. `shape-it` plans the work as a wayfinder map of decision tickets (Matt Pocock's `mattpocock-skills` plugin), with fixed limits on grilling and tickets, in three profiles: `zero-spec`, `with-spec`, `feature`. When the map is clear, run `/to-spec` and `/to-tickets`.
3. `estimate` (optional) turns the tickets into hours of agentic work, as a range per ticket and two totals, for a customer quote and for planning.
4. `/mattpocock-skills:implement` (Matt Pocock's `mattpocock-skills` plugin) takes a ticket or spec and builds it with `tdd`, reviews it with `code-review` and commits.
5. `/mattpocock-skills:tdd` (Matt Pocock's `mattpocock-skills` plugin) builds a feature or fixes a bug test-first, red → green → refactor.
6. `/mattpocock-skills:codebase-design` (same plugin) is the shared vocabulary of `tdd`; `brand-voice` is the shared writing voice of the skills that write for a person.
7. `analyze` reads a ticket or bug report and finds where the problem is, before `/mattpocock-skills:tdd` or `/mattpocock-skills:implement` fix it.
8. `review` reviews a branch or a PR for correctness, against the repo's standards and against its spec. On Azure DevOps it also finds the spec in the associated PBI.

Each skill also works on its own: `shape-it` works in a chat without a codebase.

## Skills

### Development

| Skill | What it does | Requirements |
| --- | --- | --- |
| `workspace-setup` | Sets up a workspace for agent work on any stack: code repo, reference folder for raw sources, run/debug config and `CLAUDE.md` with real commands, on Azure DevOps, GitHub or local only. Checks that the workflow skills (`shape-it`, `estimate`, bundled `/simplify`, `/code-review`) are available and warns about the missing ones. | `git`. Optional: `az` with the azure-devops extension, or `gh`, to create repos and PRs. |
| `shape-it` | Plans the work as a wayfinder map of decision tickets (Matt Pocock's `mattpocock-skills` plugin) with fixed limits on grilling and tickets, in three profiles: `zero-spec`, `with-spec`, `feature`. Then run `/to-spec` and `/to-tickets`. | Optional: `gh` or `az` to publish the backlog to GitHub Issues or Azure DevOps Boards. |
| `estimate` | Estimates the agentic work time (hours of active Claude Code session, not human time) of the tickets from `/to-tickets`: min / probable / max per ticket from a Size it assigns, widened for open risks, plus analysis, setup, deploy and correction lines. Gives a probable total for planning and a prudent one for a customer quote, writes `estimate.md` next to `spec.md` (and optionally a `summary.md` for a reader who knows nothing about the project), can set `OriginalEstimate` on Azure DevOps work items or an `estimate:<h>h` label on GitHub issues, and suggests recalibrated values from logged actuals. Runs after `/to-tickets`. | Optional: `az` to read or update Azure DevOps work items, `gh` to label GitHub issues. |
| `analyze` | Analyzes a ticket, issue or bug report (Azure DevOps, GitHub, Jira or pasted text): cross-checks docs/wiki, code, git history and the database (read-only) to find where the problem is and propose the minimal fix. The answer is short and written for a person. | None to analyze pasted text. To read tickets: Azure CLI with the `azure-devops` extension, `gh`, or a connector for other trackers. Optional: [graphify](https://github.com/Graphify-Labs/graphify), with a `graphify-out/graph.json` in the repo, so that the research subagents follow `graphify-search`. |
| `graphify-search` | Code search that starts from the graphify knowledge graph: maps symbols, callers, callees and tests before the agent greps or reads whole files. Uses rg for exact text, SQL, configuration and other branches. The agent calls it by itself in a repo or workspace that has a `graphify-out/graph.json`. | [graphify](https://github.com/Graphify-Labs/graphify) and a `graphify-out/graph.json`. Without them, the agent uses rg. |
| `review` | Reviews the changes since a fixed point (commit, branch, tag) on three axes, in three parallel subagents: Correctness (bugs, security, data loss, scale at the expected load, missing tests), Standards (the repo's documented standards plus a baseline of Fowler code smells) and Spec (what the issue or spec asked for). Each finding needs a concrete case; the findings are numbered, grouped as must, should and nice to have inside each axis, and end with a verdict. If it finds no spec, it looks for the associated Azure DevOps PBI in the commit messages, the branch name and the PR. The findings stay inside the code that the change touches or breaks; with `--notes`, problems in other code come as separate notes, not as points to close on the PR. Copied from Matt Pocock's `code-review` (MIT), with the Correctness axis of DietrichGebert's `ponytail-review` (MIT). Call it with `/mikeleg-skills:review <fixed point> [spec path] [--notes]`. | `git`. Optional: `az` with the azure-devops extension, to read the PBI. |

### Work

| Skill | What it does | Requirements |
| --- | --- | --- |
| `log-task-hours` | Logs actual hours on an Azure DevOps work item as a child Task, inferring ticket, hours and title from your Claude Code sessions. Call it with `/mikeleg-skills:log-task-hours [ticket-id]` or `/kowalski:ore`. | Azure CLI with the `azure-devops` extension, Python. Claude Code (reads the `~/.claude/projects` session logs). Organization and assignee come from the Azure CLI defaults (`az devops configure`, `az account show`). |
| `reply-draft` | Drafts a reply to a customer email as an Outlook draft, using the thread, your past replies and the current work as context. With `--send` it sends the reply directly, after it shows you recipients, subject and text and you confirm; a reply with a placeholder still to fill stays a draft. Call it with `/mikeleg-skills:reply-draft [sender, subject or work item id] [--send]` or `/kowalski:email`. | Microsoft 365 connector (Outlook). Optional: Azure CLI to read work items. |

### Content

| Skill | What it does | Requirements |
| --- | --- | --- |
| `brand-voice` | mikeleg's writing voice (direct, concrete, opinionated with humility), an Italian and English kill list of AI tells and a final pass. Shared reference read by `reply-draft`, `analyze` and `product-video` before they write text for a person; also usable directly ("rewrite it in my voice"). | None. |
| `mikeleg-brand` | mikeleg's brand system: design principles, logo, palette with measured contrast, typography, CSS variables, Google Fonts import and Tailwind mapping for any visual artifact. For writing it points to `brand-voice`, the single copy of the voice. | None. |
| `product-video` | Rules and recipes for building or revising a product promo video in Remotion: voice-over (Gemini TTS), music, highlights on app screenshots, CTA, sync and delivery checks. | Node.js with Remotion, ffmpeg, Python. Optional: Gemini API key (`GEMINI_API_KEY`) for the voice, Claude in Chrome for screenshots. |

## Agents

### kowalski

"Kowalski, analysis!" Give him a ticket, an issue or a bug report and he cross-checks wiki, code, git history and the database (read-only) to find where the problem is and propose the minimal fix. The answer is written for a person: short, with a diagram only when it helps.

Call him with `/kowalski:analisi 15307`, or just by name: `kowalski, analisi del 15307`.

His commands run the skills in this repo: `/kowalski:pianifica` ([shape-it](#development)), `/kowalski:stima` ([estimate](#development)), `/kowalski:prepara` ([workspace-setup](#development)), `/kowalski:analisi` ([analyze](#development)), `/kowalski:implementa` (Matt Pocock's `implement`, then [review](#development)), `/kowalski:email` ([reply-draft](#work)), `/kowalski:ore` ([log-task-hours](#work)), `/kowalski:video` ([product-video](#content)).

Requirements: none to analyze pasted text. To read tickets: Azure CLI with the `azure-devops` extension (Azure DevOps), `gh` (GitHub), or a connector for other trackers. Those skills have their own requirements, listed in the tables above.

## Mods

### cruscotto

A side pane in Claude Code, kept to one tab. It shows:

- usage limits (5 hours, 7 days, and Fable's own week, n/d until the host reports it), each with where it's heading by its reset at the pace so far, and a warning naming the limit that runs out first and when it hits 100%
- today's share of the weekly limit: what you used since the day's first reading, against an even split of what was left over the days to the reset
- the context split by category
- prompt-cache hit rate of the main thread and the countdown before the cache goes cold
- where your tokens go in the main thread: a turn-by-turn trace of the context, tool outputs, what the model writes, the outputs that weigh most on every request, files read again, MCP schemas
- subagents with their tokens

Rows cut short show the full text in a card when you hover over them.

A light runs back and forth along a strip while the work goes on and turns solid green when it's done. When a turn ends you get a band in the pane and, for longer turns, a toast, a system notification and a chime.

Open it with `/cruscotto`. Settings, from the plugin's configuration in `/plugin`:

| Setting | Values | Default |
| --- | --- | --- |
| `cacheTtl` | How long the prompt cache stays warm after a turn: `5m` or `1h` | `5m` |
| `notifyAfter` | From which turn length to send toast, notification and sound: `sempre`, `30s`, `2m`, `mai` | `30s` |
| `sound` | Play the end-of-work chime | `true` |

The pane's labels are in Italian.

## Repository layout

```
.claude-plugin/
  marketplace.json     # the mikeleg marketplace: defines mikeleg-skills and kowalski, lists each mod
skills/
  development/         # workspace-setup, shape-it, estimate, analyze, review
  work/                # log-task-hours, reply-draft
  content/             # brand-voice, mikeleg-brand, product-video
plugins/
  kowalski/            # skills: pianifica, stima, prepara, analisi, implementa, email, ore, video, each runs a skill from skills/
mods/
  cruscotto/           # a separate plugin: hooks/register.tsx, tests, sounds
```

Each skill lives in `skills/<category>/<name>/SKILL.md`, with any reference files or scripts next to it.

## Contributing and releasing

- New skill: add `skills/<category>/<name>/SKILL.md` with `name` and `description` in the frontmatter, add a row to the tables above and list it in the `description` of the `mikeleg-skills` entry in `.claude-plugin/marketplace.json`.
- New agent: add `plugins/<name>/skills/` and an entry in `marketplace.json` with `source: "./"` and its `skills` paths (they can include skills from `skills/`).
- New mod: add `mods/<name>/` with its own `.claude-plugin/plugin.json` and an entry in `marketplace.json`.
- Release: bump `version` in the plugin's `marketplace.json` entry (in the mod's `plugin.json` for mods), and changing a skill that kowalski wraps (analyze, reply-draft, log-task-hours, product-video, shape-it, estimate, workspace-setup, review) or `brand-voice`, which analyze, reply-draft and product-video read, needs a kowalski bump too. Installed plugins update only when the version changes.

## License

[MIT](LICENSE). `skills/development/review` is a copy of Matt Pocock's `code-review`, MIT; its Correctness axis and output format come from DietrichGebert's `ponytail-review`, MIT. Their notices are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
