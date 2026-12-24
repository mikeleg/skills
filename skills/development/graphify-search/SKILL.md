---
name: graphify-search
description: Graph-first code search. Map the code with graphify before you grep or read whole files. Use in a repo or workspace that has `graphify-out/graph.json`. Use it before you look for a symbol, its callers, callees or tests. Use it before you map a feature for an analysis or a change. Use it before you brief a subagent that will search code.
---

# Graph-first code search

The graph gives you a map of the code involved. Get the map first, then read only the code that the map shows.

## Gate

1. Find the graph root: the nearest folder with `graphify-out/graph.json`. Start at `git rev-parse --show-toplevel`, or at the working folder outside git. Then go up through the parent folders.
2. If there is no graph root, or the `graphify` command does not run, use rg for all searches.
3. If the working folder is not the graph root, add `--graph <absolute path to graph.json>` to each command.

## Search

1. Map the code involved before you open files:
   - For a known symbol, run `graphify def NAME` or `graphify callers NAME`.
   - For a topic, run `graphify query "TERM"`. Use 1 or 2 precise terms: a symbol name or one domain term.
2. Before you read a large file, run `graphify outline FILE`.
3. Read the classes and methods that the map shows, in full.

More lookups:

- `graphify callees NAME` shows what a symbol calls.
- `graphify tests NAME` shows the test files that use it.
- `graphify importers FILE_OR_MODULE` shows the files that import it.

## Results

- `callers` also runs an rg cross-check. Use the full output as the list of callers, with the "graph-miss" lines.
- If `query` truncates the output, use more precise terms.
  - To trace one path, add `--dfs`.
  - To get more output, add `--budget N`.
- Exit code 3 means an ambiguous name. Run the command again with `Class.method` or `FILE:NAME`.
- Exit code 4 means that no node matches. Use rg.
- The graph shows the last build. If it does not match a file, run `graphify update <graph root>`. This command needs no LLM.

## Use rg

Use rg for what the graph cannot answer:

- exact text and comments
- SQL and configuration
- worktrees and other folders that the graph excludes (see `.graphifyignore`)

The graph knows only the current checkout. For another branch, run `git grep <pattern> <branch>`.

## Subagents

A subagent does not get these rules from you. In each prompt for a code search, tell the subagent to invoke the `mikeleg-skills:graphify-search` skill first. Give it the absolute path of this `SKILL.md` as a fallback.
