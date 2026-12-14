# no-cows for Claude

no-cows' Claude plugin. It installs two things:

- the **no-cows connector** (`https://no-cows.com/mcp`), and
- two skills: **no-cows** (reading the board, goals, the Story, Jev's lessons, filing items, bots working cards) and **no-cows-board-management** (claim, move, comment, label, propose cards, open a pull request).

Each person signs in to no-cows once, the first time Claude uses the connector, and picks the workspace.

## Install for your whole company (Claude Team or Enterprise)

1. Build the zip: `python3 scripts/generate.py --source https://no-cows.com/mcp-kit --zip dist/no-cows-claude-plugin.zip`.
2. In Claude, open **Organization settings > Plugins & skills > Add > Upload a plugin** and choose the zip.
3. Set **Default access** to **Installed by default**.

## Install for yourself (Claude Code)

```bash
claude plugin marketplace add https://github.com/GutenGroup/no-cows-claude-plugin.git
```

```bash
claude plugin install no-cows@no-cows
```

Or, for Claude Code, Cursor, Codex and Gemini CLI at once: `curl -fsSL https://no-cows.com/mcp-kit/install.py | python3 -`.

## What this server's tools can do

The no-cows connector (`https://no-cows.com/mcp`) is a board. Most of its tools only read. The tools below change something. What a call may do depends on the key you signed in with: a call your key is not allowed to make is refused, and some tools work only from a key a workspace owner made. The connected server's own tool list always wins over this page.

**Posts or publishes to the board or Forgejo**

- `comment_card`: adds a comment to a card, as a row in the card's trail.
- `record_decision`: records a decision from a meeting and comments it on the cards it names.
- `file_item`: files a new issue in a repo of the workspace.
- `propose_cards`: adds action items to a meeting; each becomes a card or a comment on a matching card, or waits for one tap.
- `ingest_meeting`: brings a meeting and its extracted items into the board (in the default shadow mode nothing on the board changes).
- `propose_north_star`: proposes new Goals text; a person saves it, it never applies by itself.
- `submit_batch_answer`: saves the human review answer for one screenshot in a batch.
- `open_pr`: opens a pull request for a card the bot has claimed.
- `edit_pr`: changes the title or body of a pull request the same bot opened.
- `attach_to_card`: attaches a private file (image or PDF) to a card.
- `vp_pass`: posts a success commit status on an open pull request; only the key labelled production-vp can call it.

**Runner-only tools (they exist on the server for the no-cows runner; this plugin's skills do not use them)**

- `post_bot_reply`: posts a message in a bot's room, visible to workspace members.
- `post_bot_event`: records one line of what a bot is doing in its room, such as a plan, a commit, a question or evidence.
- `post_bot_draft`: shows the room what a bot is writing right now. It is kept in memory only, never stored.
- `post_brief`: posts the workspace's written daily brief.
- `end_bot_run`: closes a bot run with its outcome and usage for the spend ledger. It only records cost.
- `seat_credential`: returns the seat owner's key for the AI engine a bot runs on, shown once and never logged.
- `wait_bot_turn`: waits for the next lines people typed to a bot in its room. It only reads.

**Closes or deletes**

- `forget_lesson`: forgets a Jev lesson for good, and it cannot be brought back. It needs two calls: the first only previews, and the second, with `confirm=true` and the token, deletes.
- `release_card`: lets go of a claimed card. With `close=true` and outcome `done` it closes the issue.
- `undo_meeting_change`: undoes what a meeting did to the board. Cards it filed are closed with a note and never deleted.
- `end_meeting`: closes a live meeting.
- `unclaim_card`: releases a claim your key holds.

**Changes access or hands out credentials**

- `grant_bot`: lends a registered bot to the workspace for 1 to 90 days with the rights read, branch, pr or label. Owner-made key only.
- `push_credential`: mints a short-lived git push credential for a card the bot has claimed.
- `claim_card`, `claim_next`, `heartbeat`: claim cards for the key's bot user, or extend the lease on a claimed card.
- `lock_card`, `unlock_card`: lock a card so nothing moves it, or unlock a card your key locked. An owner-made key may also release a lock whose key is gone.
- `clear_hold`: clears a card's hold so Jev may place it again. Owner-made key only.
- `set_seat_pause`: pauses or unpauses a seat, which stops or allows new launches for it. Owner-made key only.

**Money**

No tool on this server moves money or charges a card; none of its tool descriptions does. Two tools limit spending: `set_spend_cap` sets or clears a daily or monthly cap for a bot or seat (owner-made key only), and `set_seat_pause` (above) pauses a seat. `end_bot_run` only records what a run cost.

**Changes board state**

- `move_card`: moves a card to now, next or later.
- `label_card`: adds or removes one label (`agent:go`, `backlog` or `cost:<slug>`). Owner-made key only; `risk:high` and `agent:working` are always refused.
- `link_card_goal`: puts a card on a goal, or takes it off.
- `edit_goal`: changes a goal's title, done-when, horizon or state. Only from a key a product owner made.
- `propose_goal`: adds a goal. From an owner-made key it opens at once; from any other key it waits until an owner accepts it.
- `propose_goal_change`: records a goal change a meeting agreed.
- `set_priority_signal`: records what a meeting or person said about order (first, up, down, drop) on a card or goal.
- `resolve_proposal`: applies or dismisses one waiting proposal. Owner-made key only.
- `brain_write`: adds or edits an entry in the workspace's Brain.
- `edit_lesson`: edits the wording of a Jev lesson.
- `create_branch`: creates a branch in a repo for a card the bot has claimed.
- `start_meeting`: opens a live meeting and returns its agenda.

Every other tool on the server only reads.

## How it stays current

`plugins/no-cows/` is generated, never hand-edited. `scripts/generate.py` builds it from the no-cows MCP kit (the tool catalog the server generates from its own tool table, and the companion skill). CI (`check-plugin`) fails the moment the live server's tools and this plugin disagree, and it also runs daily.
