# Arena: integration

`arena` is in `wip/`, so the plugins do not ship it. `shape-it` does not call it yet.

When `arena` is ready, do these steps in one commit.

1. Move `wip/arena/` to `skills/development/arena/`.
2. Delete this file.
3. In `skills/development/shape-it/SKILL.md`, add this paragraph after the paragraph about `grilling`, `domain-modeling`, `research` and `prototype`:

   ```markdown
   The `arena` skill is in this repo. Call it with the Skill tool (directive 11).
   ```

4. In the same file, add this directive after directive 10:

   ```markdown
   11. Arena: before you grill a ticket, find out if its answer is a one-way door (data model, platform, public contract, build or buy, a commitment to the client). If it is, resolve the ticket with the `arena` skill. An arena counts as one grilling round. Run at most two arenas per map. Never run an arena at charting or after the map is clear.
   ```

5. In the same file, add these lines to "Signs you are doing it wrong":

   ```markdown
   - You resolve a one-way-door ticket by grilling only, without an arena.
   - The map has more than two arenas.
   ```

6. In `README.md`, add this row to the Development table, before `estimate`:

   ```markdown
   | `arena` | Tests your idea against three independent alternatives (minimal, contrarian, reuse) before a one-way-door decision. The candidates never see your idea, a blind judge scores them on criteria you agreed first, and you choose. `shape-it` runs it on wayfinder tickets whose answer is hard to undo, at most twice per map. It also works on its own. | None. |
   ```

7. In `README.md`, add this sentence at the end of item 2 of "How the development skills fit together":

   ```markdown
   Inside the map, a ticket whose answer is a one-way door goes through `arena` before you choose.
   ```

8. In `README.md`, add `arena` to the `development/` line of "Repository layout".
9. In `.claude-plugin/marketplace.json`, add `arena` to the `description` of `mikeleg-skills`.
10. Bump the `version` of `mikeleg-skills` and of `kowalski`, because `shape-it` changes.

## Open points

- The limit of two arenas per map is an assumption.
- The candidates run on Sonnet. This is an assumption.
- Decide if the `zero-spec` profile needs a different limit.
