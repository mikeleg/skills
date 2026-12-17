---
name: analyze
description: Analyze a ticket, issue or bug report (Azure DevOps, GitHub, Jira or pasted text) by cross-checking docs/wiki, code, git history and data to find where the problem is and propose the minimal fix. Works in any repo. Use when the user asks to analyze/read a ticket, issue, PBI, work item or bug report (e.g. "/analyze 15307", "analizza il pbi 15307").
argument-hint: <ticket id, issue URL or description>
---

Take the problem described by $ARGUMENTS (if empty, from the user's message; if none, ask). It can be an Azure DevOps work item id, a GitHub issue number or URL, a Jira (or other tracker) key/URL, or pasted text (bug report, customer email, error, stack trace). Use the documentation and find where the problem may be.

0. **Context** (main thread): detect the tracker from `git remote get-url origin` and the shape of the input. Never guess org, project or ids: ask.
   - **Azure DevOps** (`dev.azure.com` / `visualstudio.com`): derive org and project. `https://<org>@dev.azure.com/<org>/<project>/_git/<repo>` or `git@ssh.dev.azure.com:v3/<org>/<project>/<repo>` → `ORG=https://dev.azure.com/<org>`, `PROJECT=<project>`. Wiki: `az devops wiki list --org $ORG --project $PROJECT -o table` → wiki repo URL (usually `https://<org>@dev.azure.com/<org>/<project>/_git/<project>.wiki`).
   - **GitHub**: `gh issue view <n> --comments` (or the URL). Wiki: `<repo>.wiki.git`, if it exists.
   - **Other trackers** (Jira, Linear, ...): use a connector/MCP or CLI if available in the session; otherwise ask the user to paste the text.
   - **Pasted text**: use it as is.
1. **Ticket** (main thread): read it. On Azure DevOps (`ID` = the work item id): `az boards work-item show --id $ID --org $ORG --expand all -o json`; read Title, Description, ReproSteps, AcceptanceCriteria, History, relations (parent/child/PR). Comments: REST `GET $ORG/$PROJECT/_apis/wit/workItems/$ID/comments?api-version=7.1-preview.4`. Download attachments/screenshots if needed (token: `az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798`). List the distinct requests and keywords (features, tables/views/SPs, error messages, codes quoted by the customer). Classify: **bug** (needs the root cause in code) or **operational request / data fix** (often a documented procedure + data check is enough).
2. **Parallel research**: always launch the three subagents below in one single message, so that they run in parallel (Agent tool, `subagent_type: Explore`). Do not do this research in the main thread. Do not launch the subagents one after the other. Pass each subagent the requests and keywords from step 1. Ask each subagent for a concise report with precise references, not file dumps.
   - **Docs** (`model: haiku`): sources are whatever exists: tracker wiki, in-repo docs (`docs/`, `wiki/`, README, CLAUDE.md/AGENTS.md, ADRs, the glossary `GLOSSARY.md` / `GLOSSARY-MAP.md`). Before launching, clone a wiki repo into the scratchpad yourself (Explore agents are read-only; some files fail checkout on Windows, ignore them) and pass the path. Search the keywords, favoring the sections for the current repo's product (Troubleshooting, Procedures, Projects). If the docs say nothing, the subagent must say so explicitly, so you don't mistake a silent search for "no documentation".
   - **Git history and branches** (`model: sonnet`): relevant code may not be on the main branch. `git log --all --oneline -i --grep=<word>`, `git branch -a --contains <commit>`, `git grep <pattern> <branch>`; linked PRs usually explain current behavior. Report relevant commits, PRs, branches.
   - **Code** (`model: sonnet`): for each request find the file and line causing the behavior (`path:line`) and all callers (grep), including SQL scripts/views/SPs in the repo.
   - **Graph first**: before you launch the subagents, look for `graphify-out/graph.json` at the repo root (`git rev-parse --show-toplevel`). Also check that the `graphify` command runs. If both are true, give each subagent these steps for every grep in the current checkout:
     1. For each keyword, run `graphify query "<keyword>" --graph graphify-out/graph.json`. For a symbol name, use `graphify def`, `graphify callers` or `graphify importers` with the same `--graph`.
     2. If the name is ambiguous (exit code 3), query each candidate that fits the ticket.
     3. Collect the source files of the nodes that the graph returns.
     4. Grep only those files.
     5. If the graph returns no node (exit code 4), or the grep finds nothing in those files, grep the full repo.
     6. In the report, say for each keyword which search found it: graph or full grep.
     The graph knows only the current checkout. For other branches (`git grep <pattern> <branch>`), always search in full. Without the graph or the command, all subagents search in full.
3. **Data** (main thread, only if the problem involves data): find the data source of the product. It can be a database, an API, log files, exported files or a connector/MCP in the session.
   - First, look for an MCP server in the session that reads this source, for example a SQL Server MCP with an `execute_sql` tool. Use it before any other connection.
   - If that MCP server is configured but did not connect, tell the user to reconnect it with `/mcp`. Do not change to a different connection without the user's approval.
   - If no MCP server reads the source, use the source and the connection that the repo docs or the memory name. If you find none, ask the user.
   - Never print passwords or tokens. Access the source **read-only**: only queries or calls that read. Some MCP tools can also write (for example `execute_sql`): send them only queries that read, such as `SELECT`.
   - If the docs have a query, run it as is with the ticket's values. Report real numbers (rows found, missing, already fixed), not estimates.
4. **Synthesis** (main thread): cross-check the reports, personally verify the key points cited (read the lines), and propose the minimal fix to the root cause. If a report is vague or conflicts with another, relaunch a targeted subagent instead of redoing the search yourself. Anything not verified must be stated as "not verified".

**Output**: written for a person, not for an agent. In the user's language, concise, plain words: a colleague who hasn't read the code must understand it in one read. No intro, no repetition, no internal jargon (subagents, tool output, raw logs). Follow the voice rules and the final pass in `${CLAUDE_SKILL_DIR}/../../content/brand-voice/SKILL.md`, if that file is there; this layout wins over them.
- Open with one sentence: what is wrong and why (the root cause), or "not found" and what was ruled out.
- Per request: what happens, where (`path:line`, branch or doc page, as a reference), the minimal fix. Short bullets.
- Add a small diagram (ASCII flow, sequence or table) only when the problem spans several steps, components or branches and a picture is faster to grasp than prose. Otherwise no diagram.
- Close with risks (e.g. branches to align) and open questions (max 3, numbered), only if there are any.
Keep it on one screen; extra details only on request. Do not modify code, write to the DB, or comment on the ticket without confirmation. If asked later to comment: on Azure DevOps use the REST comments API with the HTML text on a single line (`az --discussion` truncates text at the first newline); on GitHub use `gh issue comment`.
