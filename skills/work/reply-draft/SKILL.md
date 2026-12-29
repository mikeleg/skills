---
name: reply-draft
description: Draft a reply to a customer email as an Outlook draft, or send it directly with --send after the user confirms, using the thread, the user's past replies and the current work (fix, ticket, branch) as context. Use when the user asks to draft/prepare/write a reply to a customer email, e.g. "draft a reply", "reply to the customer", "prepara una bozza di risposta", "rispondi al cliente", "/reply-draft", "/reply-draft 15175".
argument-hint: "[sender | subject | work item id] [--send]"
---

Prepare a reply in Outlook through the Microsoft 365 connector.

- Without `--send`: create a draft. Never send it: the user reviews and sends it.
- With `--send`, in any position of `$ARGUMENTS`: send the reply directly, without a draft for the user to open (step 4b). Send only after the user confirms in this conversation.

The other words of `$ARGUMENTS` find the email (step 1).

1. **Find the customer email** (`outlook_email_search`, then `read_resource` on `mail:///messages/{id}`):
   - `$ARGUMENTS` is a sender (address or name) or subject text: search with it.
   - `$ARGUMENTS`, or the conversation, is an Azure DevOps work item id: run `az boards work-item show --id <id> --org <org> --expand relations -o json` and extract the customer email clues from description, history, attachments and links (sender, subject, date, quoted text). Search Outlook with those.
   - No argument: take the newest email in Inbox (order: newest).
   - `<org>`: use the default from `az devops configure --list`. If there is no default, derive it from `git remote get-url origin` (`https://dev.azure.com/<org>`). If there is no Azure DevOps remote, ask the user once.
   - If several candidates match or you are unsure, ask ONE question listing them (sender, subject, date).
2. **Gather context**:
   - Read the whole thread (search by subject/conversation), including the user's own earlier replies in Sent Items. Copy their tone, formality (tu/Lei, you/vous...), greeting and sign-off.
   - Use the current session and repo work: a fix done for the ticket, `git log`/`git diff` on the current branch, the work item state.
   - Explain things in business terms: no file names, stack traces or internal ticket jargon, unless the customer is technical and asked for them.
   - Never invent facts, dates, commitments, prices or release dates. When something needed is unknown, insert a clearly marked placeholder in the customer's language (e.g. `[DA CONFERMARE: data di rilascio]`, `[TO CONFIRM: release date]`) and report it in the output.
3. **Write the reply**:
   - Same language as the customer email.
   - Answer every question the customer asked.
   - Concise, no AI-sounding filler. Write the body in the user's voice: read `${CLAUDE_SKILL_DIR}/../../content/brand-voice/SKILL.md`, if that file is there, and run its final pass. The thread's formality, greeting and sign-off still win over it.
   - Close like the user's past replies. If Outlook adds a signature automatically, do not add a signature block: reuse only the closing name line seen in past replies.
4. **Create the draft** (without `--send`):
   - `outlook_create_reply_all_draft` if the original has recipients other than the user (To/Cc); otherwise `outlook_create_reply_draft`.
   - Body as HTML (`<p>`, `<br>`, `<ul>`/`<li>`, allowed tags only), `bodyType: html`.
   - Do not send: the user reviews and sends the draft themselves. Without `--send`, never call `outlook_send_draft`.
   - If the user asks for changes afterwards, use `outlook_update_draft` on the same draft; do not create a new one.
4b. **Send directly** (with `--send`):
   - If the reply has a placeholder (`[DA CONFERMARE: ...]`, `[TO CONFIRM: ...]`), do not send. Create the draft as in step 4, and tell the user which placeholders to fill.
   - Show the user, in one message: the recipients (To and Cc, the same as reply-all or reply in step 4), the subject and the full text of the reply.
   - Ask the user to confirm the send. Wait for the answer. A sent email cannot be recalled.
   - Send only after an explicit yes in this conversation. A yes from an earlier email does not count.
   - Send with the connector's tool that sends a reply directly, if it has one. If it has none, create the draft as in step 4 and send it at once with `outlook_send_draft`.
   - If the user asks for changes, show the new text and ask again.
   - If the user does not confirm, keep the reply as a draft (step 4) and say so.
5. **Output**: one or two lines with recipient(s), subject and the draft `webLink`, plus any placeholders the user must fill. After a send: recipient(s), subject and "sent".
