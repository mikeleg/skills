---
name: arena
description: >-
  Test the user's idea against three independent alternatives before a one-way-door decision: blind candidates, a blind judge, and the user chooses. shape-it runs it on wayfinder tickets whose answer is hard to undo. It also works on its own. Trigger phrases: "arena", "challenge my idea", "give me alternatives", "is there a better way", "mettila in arena", "sfida la mia idea", "dammi delle alternative".
argument-hint: "<question> [your idea]"
---

# Arena

The arena tests the user's idea against independent alternatives before a decision that is hard to undo. The value comes from independence. The candidates never see the user's idea, so they cannot anchor on it. This is "Design It Twice" (Ousterhout) applied to a decision, not to an interface.

Reply to the user in the user's language. Write the record in English, unless the user asks otherwise.

## When to use

- The answer is a one-way door: data model, platform, public contract, build or buy, a commitment to the client.
- The user has an idea and wants to know if a better route exists.
- shape-it sends a wayfinder ticket here (shape-it, directive 11).

## When not to use

- The answer is a two-way door. Propose a choice with a one-line reason and stop.
- One correct answer exists and research can find it. Use `research`.
- The user already compared the alternatives and only wants the plan.

## Where the record goes

- Inside a wayfinder map: `.scratch/<effort>/arena/NN-<slug>.md`, where `NN` is the ticket number. Link the record from the ticket. With a GitHub or GitLab tracker, put the record in the resolution comment.
- On its own: `.scratch/arena/<slug>.md`.

## Procedure

### 1. Seal the user's idea

1. Ask the user for the idea in three to five lines, if the conversation does not already state it.
2. If the user has no idea, write "none" and continue with three candidates.
3. Write the idea in the record as candidate "User".
4. Do not show the idea to a subagent before step 5.

### 2. Write the brief

1. Write a neutral brief: question, destination, constraints, appetite, non-goals.
2. Inside a map, take the destination and the constraints from the map and from the closed tickets.
3. Remove each word that points to the user's idea, such as the tools, patterns or vendors that the user chose.
4. Write three to five judging criteria. Include cost in hours and reversibility.
5. Show the brief and the criteria to the user in one message.
6. Get the agreement of the user before you go to step 3.

Note: Agree on the criteria before anyone sees the candidates. Criteria written after the candidates tend to favour the candidate that you already like.

### 3. Fan out

Spawn three subagents in parallel. Give each subagent a fresh context, the same brief and one stance:

- **Minimal**: find the smallest route that reaches the destination inside the appetite. Cut everything else.
- **Contrarian**: find the largest assumption in the brief. Design a route that does not need it.
- **Reuse**: build as little as possible. Use existing products, services, libraries or a manual process.

Add a fourth stance only if the user asks for it. Use **Outsider**: solve the problem as a team from a different domain would.

Run the candidates on Sonnet, unless the user asks for a different model.

Each subagent returns at most 15 lines, in this form:

```
Route: what to do, in 3-5 lines
Bet: the assumption this route depends on
Weakest point: where the route fails first
Cost: order of magnitude, in hours of agentic work (active Claude Code session time)
Reversibility: one-way door | two-way door
Kill signal: the fact that proves this route wrong
First step: one action
```

Do not give the criteria to the subagents. Do not let a subagent see another candidate.

### 4. Check the spread

- If two candidates give the same route, merge them and tell the user. Convergence is a signal, not a failure.
- If a candidate misread the brief, correct the brief. Then run that candidate again, and only that one.

### 5. Judge blind

1. Write the user's idea in the same 15-line form.
2. Mark each field that you wrote and the user did not state.
3. Give the candidates random labels from A to D.
4. Spawn one judge subagent with a fresh context.
5. Give the judge the brief, the criteria and the labelled candidates. Give it nothing more.
6. Tell the judge to score each candidate on each criterion from 1 to 5, with one line of evidence per score.
7. Score the candidates yourself, separately from the judge.
8. Where the two scores differ by two or more points, write the reason.

### 6. Present

Show these items in this order:

1. Each candidate in its 15-line form, with its label only.
2. One table: the candidates in columns, the criteria in rows, the two scores in each cell.
3. The label of the user's idea.
4. The strongest attack on the user's idea. Write the case of the best alternative against it in at most five lines.
5. Your recommendation in one sentence. Propose a hybrid only if its parts fit together.

Give a clear opinion. The user wants a strong read, not a menu.

### 7. Let the user choose

The user chooses. Never choose for the user. The user has four choices:

- Take one candidate.
- Take a hybrid. Write which part comes from which candidate.
- Keep the original idea. Ask the user to answer the strongest attack in one line. Write the answer in the record.
- Change the brief and run the arena again. Do this at most once.

If the decision belongs to the client, the consultant does not choose. Add the candidates as options to the "Domande al cliente" ticket and stop.

### 8. Record and hand off

1. Write the record with the template below.
2. Inside a map, give the choice to wayfinder as the answer of the ticket. Wayfinder closes the ticket as usual.
3. Add one line for each rejected route to the map **Notes**, under "Routes considered", with the reason it lost. This stops later sessions from opening a closed route again.
4. On its own, name the next step to the user in one sentence.

## Rules

- Run one arena per question.
- No subagent sees the user's idea before step 5.
- No subagent sees another candidate before step 5.
- Steps 1, 2 and 7 need the user. Do not answer for the user.
- Keep each message to the user short. Long candidates cause decision fatigue.
- Do not invent constraints. Mark each assumption as an assumption.

## Record template

```markdown
# Arena: short title

- Date: YYYY-MM-DD
- Question: ...
- Ticket: link, or "none"
- Chosen: Minimal | Contrarian | Reuse | User | hybrid

## Brief

## Criteria

## Candidates

### Minimal
### Contrarian
### Reuse
### User

## Scores

| Criterion | Minimal | Contrarian | Reuse | User |
|---|---|---|---|---|

## Strongest attack on the user's idea

## Decision

The choice and the reason. If the user kept the original idea, the user's answer to the attack.
```

## Signs you are doing it wrong

- A subagent prompt contains a word from the user's idea.
- You wrote the criteria after you read the candidates.
- You chose for the user, or you closed the ticket before the user chose.
- You ran an arena on a two-way door.
- A candidate is longer than 15 lines.
