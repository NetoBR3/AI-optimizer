---
name: ai-optimizer
description: Measures and improves a person's Claude Code setup (CLAUDE.md, memory, agents, plugins, hooks, model and effort) with a fixed eval of real tasks. Use when the person says "AI optimizer", "run the optimizer", "optimize Claude", "improve Claude", "Claude keeps making mistakes", "Claude forgets my rules", "it is spending too much", "review my CLAUDE.md", "audit my setup", "organize my agents", or asks for a plan to make Claude better, faster or cheaper. Also use before creating new rules, agents or reviewers.
---

# AI Optimizer

A 6-phase method to improve a person's Claude Code setup. It is based on Anthropic's official writing about agents, context and evals (list at the end).

## The core idea

Three rules hold the method together:

1. **Start simple.** Add a rule, agent or reviewer only when a measured failure asks for it. Every piece costs tokens and attention in every session.
2. **Measure before you change.** Without a fixed eval, nobody knows whether a change helped. The person judges by eye and the setup only grows.
3. **Every piece assumes a weakness of the model.** The model improves and the assumption gets old. A piece that no longer holds the score up goes away.

## Warnings before you start

- Back up the configuration files before any change. Use git if the folder already has it.
- Change one piece at a time. One big simplification usually makes things worse and hides the cause.
- Turn things off instead of deleting them. The person may want them back.
- Change nothing until the person approves the phase. Show what you found and your recommendation.
- The eval must not send e-mail, publish, buy or delete. Run the tasks with read-only tools.

## Phase 0: build the eval

The eval is a fixed set of real tasks with a known right answer. It is the ruler for every other phase.

1. Collect 20 to 50 tasks. Take each one from a real failure: a correction the person already made, a rule Claude forgot, a repeated complaint. The memory and the session history are the best sources.
2. Write each task without ambiguity. Two people who know the subject would give the same verdict.
3. Include cases on both sides. Example: tasks where Claude must ask and tasks where it must not. A one-sided eval creates a Claude that always does everything.
4. Check with code whatever code can check: sentence length, forbidden word, required term, format. It is fast, cheap and repeatable. Use a model as judge only for what needs judgment. Give the judge one criterion at a time.
5. Run each task at least 3 times. Claude varies from run to run. A single run misleads.
6. Record the starting score: pass rate, input tokens, output tokens, turns and time.
7. Read the answers that failed. Sometimes the task or the checker is wrong, not Claude. Fix the eval before you trust the score.

In Claude Code, `claude -p "<task>" --output-format json` runs one task with no screen and returns the text, the cost and the token usage. Run it in the folder where the person works, so their rules and memory load.

### Ready-made scripts

The `scripts/` folder of this skill has the eval ready. Do not write another one.

| File | What it does |
|---|---|
| `scripts/run.py` | Runs the tasks on Claude with read-only tools and records score and cost. |
| `scripts/check.py` | Grades each answer by code. The header lists the fields of a task. |
| `scripts/weekly.py` | Runs the whole eval and compares it with the previous run. Prints "NO DROP" or "DROP". |
| `scripts/tasks-example.json` | A template with 4 tasks. Replace them with the person's tasks. |

1. Create the folder `~/claude-eval` (or another one, with the `EVAL_DATA` variable).
2. Save the person's `tasks.json` in it, in the format of the example.
3. Run `python scripts/run.py <label> 3`. The label names the run, for example `before`.
4. Run only some tasks by adding their ids: `python scripts/run.py test 3 id-one id-two`.
5. To test a variation, use the variables: `EVAL_EFFORT` (effort), `EVAL_EXTRA` (options for `claude`, such as `--model sonnet`), `EVAL_SETTINGS` (a settings file) and `EVAL_DIRS` (extra folders to read).

## Starter pack: rules that already proved themselves

These rules raised the score in the real case. Offer them to the person in Phase 1, right after the first score. Adapt the numbers and the language to the person. Add one group at a time and run the eval after each one. Keep a group only if the score rises or the cost falls.

**A visible sign that the rules loaded** (CLAUDE.md)

1. Start every answer with my first name: "Ana,".

This is a canary. When the name is there, the person sees at a glance that Claude read the rules. When the name is missing, Claude is answering without the rules, and the person should distrust that answer. Add one eval task that only checks the name (`starts_with`).

**Shorter, more direct answers** (CLAUDE.md)

1. Answers to me: up to 30 words. Say the conclusion first. Go over 30 only when I ask for detail, steps or a report.
2. Do not add context, sources, caveats or offers of help I did not ask for.
3. Yes-or-no question: one sentence with the answer and one with the reason. Stop there.
4. Steps: write only the numbered list, with no sentence after it.
5. A fact read from memory: do not state the age of the data, do not say "I did not verify" and do not say "this comes from memory".
6. In conversation, no tables. A report or comparison I ask for: tables only, one page.
7. Give one recommendation, not a list of options.

**Less asking** (CLAUDE.md)

1. Do it without asking. Ask only before sending, publishing, spending or choosing a brand.
2. Every question to me comes with clickable options, never at the end of a text.

**Memory in order**

1. The memory index holds one line per file and stays under 150 lines.
2. Write every fact with its date.
3. Old fact: fix the file. Do not add a new fact that contradicts the old one.
4. A long memory file starts with a two-line summary.
5. Check the index against the files. A stale index line beats the correct file.

**Hooks for the "never" rules**

1. Deny sending e-mail from the wrong address or through the wrong tool. Drafts only.
2. Deny deleting old versions in the folders the person names.
3. Ask before changing production data.

**Lean team**

1. Routine e-mail drafts get a self-check, not a reviewer agent.
2. Reviewers stay where a mistake is expensive: purchases, prices, published images.
3. A reviewer judges like the person does and gets its own eval of approved and rejected pieces.

**Weekly watch**

1. Schedule `scripts/weekly.py` once a week.
2. Warn the person only on "DROP".

## Phase 1: trim the context

Everything that loads in every session competes for the model's attention. The more text, the worse it follows each line.

Measure first:

| Item | Where to look | Official reference |
|---|---|---|
| CLAUDE.md | lines in the file | up to 200 lines |
| MEMORY.md | lines and size | only the first 200 lines or 25 KB load |
| Agents | how many, and the size of the descriptions | short descriptions; warning above 15k tokens |
| Plugins, skills and connectors | how many are on | names and descriptions always load |

Then fix:

1. Keep in CLAUDE.md only what applies to every session. The test for each line: Claude would get it wrong without it.
2. A rule for one project goes in that project's CLAUDE.md, or in a path-scoped rule in `.claude/rules/`.
3. A multi-step procedure becomes a skill. A skill shows only its name and description until someone needs it.
4. Importing with `@` saves nothing. The imported file loads too.
5. If the person opens every session in the same folder, the memory of every subject loads together. Recommend opening each project in its own folder.
6. Turn off unused plugins, connectors and skills.

## Phase 2: resolve conflicting rules

When two rules contradict each other, Claude picks one at random. The person sees this as "it forgets".

1. Read all rules and memories at once. List the pairs that fight.
2. Show each pair to the person. They decide which one wins, or in which case each one applies.
3. Fix the old file. Do not add a new rule on top of the old one.

## Phase 3: turn hard rules into hooks

Text in CLAUDE.md is context, not a lock. Claude can fail to follow it. A rule with no exceptions needs a hook or a denied permission.

1. Find the "never" and "always" rules with real damage if they fail: sending from the wrong address, publishing without an order, deleting a file.
2. Create a hook that runs before the tool and blocks the action.
3. Test the hook with one case that must pass and one that must be blocked.
4. Repeating the rule in capital letters does not help. If a rule needs shouting, it needs a hook.

## Phase 4: review agents and reviewers

Several agents spend 3 to 10 times more tokens than one agent on the same task. They are worth it in three cases: the context of one part pollutes the rest, the parts really run in parallel, or a part needs its own tool.

1. Distrust a team split by role (planner, executor, reviewer, supervisor). It spends more on talk between agents than on work, and each handoff loses context.
2. Keep the reviewer that has a concrete criterion and its own tool. Example: checking a text letter by letter against the original.
3. Give every reviewer a written criterion and a limit of 3 rounds. A reviewer with no criterion approves too early or never finishes.
4. Every request to an agent carries four things: goal, answer format, tools and limits. A vague request creates repeated work.
5. Routine tasks use a cheaper model. Keep the strong model for what is hard.
6. Test each cut on the eval. Remove one piece, run, compare. Same score with less spending: the piece goes.

## Phase 5: tune model and effort

1. Start at medium effort.
2. Run the eval at medium and at high.
3. Raise the effort only if the score rises. High effort with no gain is pure spending.

### Test the model split

A popular setup splits the work by model: a mid model runs the session, a small model runs search subagents, a strong model reviews, and the strongest model is the advisor. Do not adopt it on faith. Test each piece on the eval.

1. Run the eval once per candidate main model: `EVAL_EXTRA="--model sonnet" python scripts/run.py sonnet 2`. Repeat for the small model and for the model the person uses today.
2. Run the mid model with an advisor: `EVAL_EXTRA="--model sonnet --advisor opus"`. The advisor must rank at or above the main model.
3. Compare score and cost per answer. Pick the cheapest model that keeps the score.
4. Keep the strong model for reviewers and for hard, long work. The eval of short tasks does not measure that work.

What one real case measured, on 38 short rule-following tasks:

| Setup | Score | Cost per answer |
|---|---|---|
| Mid model alone | 99% | US$ 0.021 |
| Mid model + stronger advisor | 96% to 99% | US$ 0.020 to 0.052 |
| Small model alone | 82% | US$ 0.004 |

The advisor changed nothing on short tasks: the mid model alone scored the same for the same cost or less. The small model lost 17 points, so it stayed only in read-only search subagents. A second test used 7 fact-finding tasks where the main model had to delegate the search:

| Setup | Right answers | Cost per answer | Time |
|---|---|---|---|
| Mid model searches by itself | 14 of 14 | US$ 0.084 | 13 s |
| Mid model + small-model search subagent + strongest advisor | 13 of 14 | US$ 0.099 | 29 s |
| Mid model + mid-model search subagent + strongest advisor | 13 of 14 | US$ 0.143 | 21 s |

For a single lookup, a subagent cost more and took twice as long, with no gain. The small-model subagent was the cheaper of the two subagents with the same score. The advisor was never called. Subagents pay off when the search would flood the main context or when several searches run in parallel, and this test does not measure that. To force a subagent's model in a test, declare the agent with `--agents` and a `model` field, then confirm the model in `modelUsage` of the JSON output.

Check which model your default really is before you label a run: in this case the "strongest model" baseline turned out to be the mid model with an advisor.

## Phase 6: keep the eval alive

1. Every new failure becomes a new task in the eval.
2. Read a few answers every week. The number alone hides problems.
3. An eval at 100% only detects regressions. Add harder tasks to measure improvement.
4. Run the eval after every model change or big rule change.

## Lessons from a real case

One owner applied the 6 phases in one day. The score went from 42% to 96%. What the measurements showed:

1. **Do not accuse without testing.** Every suspected cause becomes an A/B test. An "almost certainly guilty" plugin was only proven by running the eval with and without it.
2. **A rule with a number works.** "Be concise" changed nothing. "Answers up to 30 words" took the score from 42% to 74% by itself.
3. **Smaller context does not always help.** Splitting the memory index doubled the turns and did not raise the score. The change was reverted.
4. **Measure the weight before you cut.** Run the same minimal question with and without connectors, plugins and agents. In this case connectors weighed 9% and shortening agents would cut 3%. Not worth the risk.
5. **The memory index gets old.** The index always loads and the file does not. A stale line in the index (an old price, a replaced rule) beats the correct file. Check the index against the files.
6. **Reviewers need an eval too.** Give the reviewer pieces the person already approved and pieces they already rejected. Count wrong approvals and wrong rejections. In this case the reviewer was checking against an old version of the product.
7. **The answer key gets old too.** A piece "approved" months ago may be wrong today. When the reviewer and the key disagree, show the piece to the person.
8. **Measure the before.** Run the new task before you save the new rule. If you forgot, revert the rule for a few minutes, measure and restore.
9. **Hooks deny.** Deny what can never happen (sending from the forbidden address, deleting an old version). In this case a hook that only asked let the command through in automatic mode. Test the hook live with a harmless command, not only with a unit test.
10. **Parallel work goes to its own session.** The main subject does not stop and each session keeps its own context.
11. **Schedule the eval.** One run per week, with a warning only when the score drops beyond the noise. With 3 trials per task, a 5% difference is noise.
12. **A routine reviewer may not be worth it.** A reviewer on every e-mail draft gave the same score (14 of 15) and cost 2.6 times more. It was removed. The reviewer stayed only where a mistake is expensive.
13. **Read the failures and write the exact rule.** The long answers always carried the same extras: the age of the data, "I did not verify", a sentence after the list. A rule that forbids each extra by name took the score from 89% to 96%.
14. **A long memory file needs a summary at the top.** A file with a lot of history makes Claude dump the history. Two summary lines at the start help.
15. **Social media tricks go through the eval too.** Before adopting a tip (a cheaper model with an advisor, new agents), read the official page and run the eval with and without it. In this case the advisor changed nothing on short tasks, and the real saving came from the cheaper main model alone.

## Routine

1. Run `python scripts/weekly.py` once a week. A Claude Code scheduled task can do it alone.
2. Warn the person only when the output starts with "DROP".
3. Every correction the person makes day to day becomes a new task in `tasks.json`.
4. Run the whole skill again at every model change.

## How to deliver the result

Talk to the person the way their rules ask. At the end of each phase, show:

1. The score before and after.
2. What changed, one line per change.
3. What was not measured or not verified.
4. The recommendation for the next phase. Give one recommendation, not a list of options.

## Sources

- Building effective agents (Anthropic)
- Effective context engineering for AI agents (Anthropic)
- Demystifying evals for AI agents (Anthropic)
- When to use multi-agent systems, and when not to (Anthropic)
- How we built our multi-agent research system (Anthropic)
- Harness design for long-running apps (Anthropic)
- Claude Code documentation: memory, best-practices, costs and sub-agents
