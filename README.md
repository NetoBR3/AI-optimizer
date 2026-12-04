# AI-optimizer

A skill for Claude Code. It measures and improves a person's Claude setup: rules, memory, agents, plugins, hooks, model and effort.

The base is a fixed eval of real tasks. The skill measures first, changes one piece, and measures again.

In the case that produced this skill, the score went from 42% to 96% in one day.

It also ships a starter pack of rules that already proved themselves: a first-name canary that shows the rules loaded, shorter and more direct answers, less asking, memory in order, hooks for the "never" rules, a lean team of agents and a weekly watch.

## Install

1. Download this folder (**Code → Download ZIP**, or `git clone`).
2. Copy the `ai-optimizer` folder to `~/.claude/skills/`.
3. Open Claude Code.
4. Type: `run the optimizer`.

In the Claude desktop app, install the `ai-optimizer.skill` file in Settings → Skills.

## Prompt to paste

With nothing installed, paste this into Claude Code:

```
Read the file ai-optimizer/SKILL.md in this folder and follow its method on my Claude Code setup. Start with Phase 0. Use the scripts in ai-optimizer/scripts. Back up my files before changing anything. Change nothing until I approve each phase. Talk to me in my language.
```

## Routine

1. Run `python ai-optimizer/scripts/weekly.py` once a week.
2. Read the last line: "NO DROP" or "DROP".
3. Add each new failure as a task in `~/claude-eval/tasks.json`.

## What the eval does not do

The eval runs with read-only tools. It does not send e-mail, publish, buy or delete.

## Requirements

- Claude Code installed (`claude` in the terminal).
- Python 3.9 or newer.
