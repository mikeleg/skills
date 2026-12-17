---
name: log-task-hours
description: Log the actual hours (Completed Work) on Azure DevOps by creating a child Task of the ticket, deducing ticket, hours and title from the work done with Claude. Use ONLY when the user asks to enter/log/record hours (e.g. "log my hours", "segna le ore", "/log-task-hours", "/log-task-hours 15175").
argument-hint: "[ticket-id]"
---

Log the actual hours on an Azure DevOps ticket (any organization and project). The user does NOT provide hours or title: you deduce them.

0. **Organization and assignee**: `<org>` is the default from `az devops configure --list` (`organization = ...`). If there is no default, derive it from `git remote get-url origin` (`https://dev.azure.com/<org>`). `<me>` is `az account show --query user.name -o tsv`. If either is still missing, ask once for it.
1. **Ticket**: from `$ARGUMENTS`; otherwise from the current conversation, the branch name or folders like `Ticket-<id>`. If several candidates remain, or none, ask which one (a single question).
2. **Parent**: `az boards work-item show --id <id> --org <org> --expand relations -o json` → `System.TeamProject`, `System.AreaPath`, `System.IterationPath`, `System.Title`, children (`System.LinkTypes.Hierarchy-Forward`).
3. **Hours already logged**: for each child Task read `Custom.Effectivedate` (or `System.CreatedDate` if missing); take the most recent as `<from>`, so the same work is not counted twice. With no child Tasks there is no `<from>`: run the script without `--dal`.
4. **Hours worked**: `python "${CLAUDE_SKILL_DIR}/active_session_time.py" <id> [--dal <from>]`. It sums the time in which the agent works in the Claude Code sessions that mention the ticket. Subagents count and the user's time does not. Pauses of more than 15 minutes do not count. The script gives **exact hours with two decimals**. If TOTALE is 0, say so and ask for the hours.
5. **Title** — chosen with the Clean Code rules for meaningful names:
   - **reveals intent**: says what was done and on what, without having to open the ticket (verb/action + domain object: "Ripristino impianti LA RUSSA a mai rivalutati");
   - **domain language**: use the terms of the ticket and of the business (impianto, verifica, amministratore, rivalutazione ISTAT…), not needless technical details;
   - **no noise or generic words**: "fix", "varie", "lavoro", "attività", "modifiche", "ticket <id>" add nothing the reader could not guess without the ticket, so avoid them;
   - **specific but short**: max ~60 characters, written in Italian, a single thing; if the sessions cover several activities, name the predominant one.
   Sources: the current conversation, the `ai-title` records and the user messages of the sessions listed by the script.
6. **Summary**: show on one line `#<id> "<parent title>" → Task "<title>" <hours>h (<sessions/time ranges>)` and ask for confirmation; create the Task only after the user's ok. If the user corrects hours or title, use theirs.
7. **Create the Task** (same project/area/iteration as the parent):
   ```
   az boards work-item create --org <org> --project "<TeamProject>" --type Task --title "<title>" --assigned-to <me> --area "<AreaPath>" --iteration "<IterationPath>" --fields "Microsoft.VSTS.Scheduling.CompletedWork=<hours>" "Custom.Effectivedate=<current UTC time, format YYYY-MM-DDTHH:MM:SSZ>" -o json
   ```
   If `Custom.Effectivedate` does not exist in the project's process, retry without it and report it.
8. **Link and close**: `az boards work-item relation add --id <new> --relation-type parent --target-id <id> --org <org>`, then `az boards work-item update --id <new> --state Done --org <org>`.
9. **Verify**: re-read the Task (`CompletedWork`, `Custom.Effectivedate`, `System.Parent`, `State`).

Output: one line, e.g. `✅ Task #15345 "Analisi e fix rivalutazione ISTAT" → 2.5h on #15175 (Done)`. Do not touch the parent ticket.
