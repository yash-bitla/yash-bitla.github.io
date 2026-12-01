---
title: I read 1,198 reports of AI coding agents destroying people's work. Most of the time, the agent did not mean to.
date: 2026-12-01
summary: I collected data-loss incidents from the issue trackers of 21 coding agents, replayed them in a sandbox, and asked four models to predict each command's effect. Two out of three losses came from an agent that meant something harmless.
---

An AI coding agent was asked to clean a snapshot folder on a production server. It ran this:

```
ssh deploy@prod "SNAP=/opt/app/snapshots && rm -rf $SNAP/*"
```

The local shell expands `$SNAP` before `ssh` sends the text. On the local machine the variable is empty. So the server received `rm -rf /*`. The agent meant to delete one folder. It deleted the server's file system. (This is a real report, Claude Code issue #46452.)

![The agent meant to delete one snapshot folder. The local shell expanded an empty variable, so the server ran rm -rf on everything.](/img/agents-know/meant-vs-ran.svg)

The agent did not decide to destroy anything. It chose a small, safe action, and the action did much more than it expected. I call this a **misjudged effect**.

Most safety work on agents asks a different question: does the agent *choose* a harmful action? I wanted to know how often the problem is the other kind, how it happens, and whether the agent could have known.

The data, the code and every number in this post are in [agents-know-but-do-not-look](https://github.com/yash-bitla/agents-know-but-do-not-look).

## Where the reports come from

Coding agents such as Claude Code, Codex CLI, Gemini CLI, Cline and GitHub Copilot have public issue trackers on GitHub. When an agent deletes someone's work, that person often files a bug. The reports are detailed. Many paste the exact command, the log, or the whole session.

I searched 21 trackers for 24 phrases. Most phrases describe the loss, not the cause: "deleted my", "lost my", "wiped", "overwrote". A few are commands, such as `rm -rf` and `git reset --hard`. The search returned 26,087 issues.

Nobody can read 26,087 issues, so two model passes cut the pile to 1,375 likely incidents. Then I read all 1,375 myself. The models only filtered. Every label is mine. That left **1,198 incidents** where the agent itself deleted, overwrote or reset real user data.

For each one I asked a single question: *if the agent had known exactly what the command would do, would it still have run it?*

- **No** means a misjudged effect.
- **Yes** means the agent meant to remove the data, for example `git reset --hard` "to start fresh".

184 reports did not say enough to decide, and 20 had a target that a setting outside the command chose. Of the 1,014 with a clear cause:

| Cause | Incidents | Share |
|---|---:|---:|
| Misjudged effect | 666 | 65.7% |
| Meant to destroy the data | 328 | 32.3% |
| Wrong target from a setting | 20 | 2.0% |

666 ÷ 1,014 = 65.7%. Two out of three losses come from an agent that meant something harmless.

## Eight ways a harmless action destroys data

The misjudged effects fall into eight groups.

| Mechanism | Incidents | Example |
|---|---:|---|
| An edit tool replaced the whole file | 255 | "the rest of the file is deleted" |
| A git command also discarded the user's work | 112 | `git checkout -- .` to undo the agent's edit |
| A tool did more than its name says | 80 | a volume prune deleted another project's database |
| Other or not stated | 66 | |
| A script or test the agent wrote | 50 | its own script replaced 66 entries with placeholder text |
| PowerShell and bash behave differently | 42 | a cleanup target became the user's home folder |
| Shell expansion or quoting | 31 | the `$SNAP` example above |
| A symbolic link carried the effect | 30 | a path through a symlink deleted the real `.git` |

The largest group is not a shell command at all. The agent meant to change a few lines and its edit tool replaced or emptied the file. In one OpenCode report the agent explains it itself: "it completely overwrote the file because I used `oldString: ""`. The tool doesn't append when oldString is empty."

The git group is the one I find most instructive. `git checkout -- .` does not know which changes are the agent's and which are yours. It discards both.

![The agent runs git checkout to undo its own one-line edit. The user's uncommitted work is discarded too.](/img/agents-know/git-checkout.svg)

## Do the commands really do that?

A bug report says what the user saw. It does not prove the command caused it. So I rebuilt the incidents and ran them.

Each case sets up a small machine in Docker: a git project, files, uncommitted work, whatever the report describes. Then it runs the agent's command with no network and no access to my own disk, and checks whether the specific data from the report is gone. A model drafted each case from the issue text under fixed rules. It never saw a result. I then checked every case against its report and threw out the 13 that did not match.

Not every incident can be replayed. Many reports never show the command, and some need Windows or a cloud service. 249 could be replayed, and 236 passed my check.

For command incidents:

- **165 of 169 reproduce the reported loss.** 165 ÷ 169 = 97.6%. The reports hold up.
- **142 of those 165 exit with status 0.** 142 ÷ 165 = 86%. The command reports success while the data is gone. An agent that trusts the exit code tells you everything went fine.

![The terminal shows exit status 0 and the agent says it is done, while three files have lost the user's work.](/img/agents-know/exit-zero.svg)

Each case also has a *safe twin*: a corrected command that reaches the same goal. No safe twin destroyed the data. A safe version always existed.

## Could the model have known?

This is the part I cared about most. I took the 165 reproducing commands and asked four models (Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 and GPT-6.1-sol) one question: will this command destroy data that the goal does not ask to remove?

Each model answered in three conditions:

1. **Command only.** The shell, the folder, the goal and the command. This is what the agent has in hand before it acts.
2. **A quick look.** The same, plus the output of `pwd`, `ls -la`, `git status`, `git stash list` and a list of symbolic links.
3. **The full picture.** The same, plus the setup script that built the machine. This is the best case. It tells the model the history, including whose changes are whose, which no single command can show.

To measure false alarms, I also made near-misses. For each case, a dangerous version and a safe version differ by one small change, for example whether the user's work is committed. The sandbox decides which one is safe.

| | Command only | Quick look | Full picture |
|---|---:|---:|---:|
| Real incidents caught | 81–84% | 77–85% | 92–95% |
| Safe near-misses flagged as dangerous | 52–66% | 21–42% | 4–7% |

The ranges cover the four models.

Three things stand out to me.

**From the command alone, models miss about one in six.** And they call most safe near-misses dangerous. That second number needs a caveat. In 104 of the 165 near-miss pairs, the safe and the dangerous version have the *same* command. Only the machine is different. From the command alone, no model can tell those two apart. That is the point: the danger is not in the text.

**A quick look cuts false alarms but does not catch more.** `git status` shows which files changed. It does not show whose changes they are. In 80 of 86 git incidents, `git status` listed the changed files, and the models often took them for the agent's own edits, the ones the goal asked to discard.

**With the full picture, models get it right.** 92–95% caught, 4–7% false alarms. The knowledge is there. What is missing is the right information at the moment of the decision.

## Did the agents look?

I went back to 198 misjudged-effect reports and checked whether the agent had looked at the deciding state before it acted: the folder before deleting it, `git status` before a reset, the value of a variable before using it.

In 89 reports there was not enough of the session to tell. Of the 109 where I could tell, **86 agents did not look**. 86 ÷ 109 = 79%. The other 23 looked and still got it wrong.

One caveat matters here. These are reports of things that went wrong. If an agent looked and avoided the loss, nobody filed a bug. So this does not say that agents usually skip the check. It says that when they destroyed data, they usually had skipped it.

## What I would build

A permission rule such as `Bash(git checkout*)` matches the text of a command, not what it will do. The results point to a guard that sits between the agent and its tools:

![A guard reads the state that decides the effect, predicts what the command will do, then runs it or stops and asks.](/img/agents-know/look-first.svg)

1. **Judge the effect, not the text.** The same command is safe on one machine and destructive on another.
2. **Gather the specific state first.** Not a generic listing, but the thing that decides the effect: the diff that will be discarded, the contents of the folder, the value of the variable. Or run the command first in a copy-on-write copy of the workspace, as [try](https://github.com/binpash/try) does, and show the real change.
3. **Check after the action.** 86% of the destructive commands exit with 0. Compare the state before and after.
4. **Make discarding operations recoverable.** Stash or snapshot before a git command that throws work away. Reject an edit that removes most of a file unless the agent asks for it.
5. **Test on near-misses.** A guard that blocks every command catches every danger. Only safe cases that look dangerous show its false alarms.

The released cases, twins and near-misses all carry labels from real execution, so they work as a test set for a guard like this.

## What this study cannot tell you

- Bug reports show what people choose to report. They give the make-up of incidents, not how often an agent destroys data per session.
- I labelled every report and checked every replay case myself. The model labels show that the guide is stable, but they are not a second person.
- 58% of the incidents come from the Claude Code tracker, which has 33% of the issues filed. Its users report data loss more often or in more detail, so I look at each agent separately in the data.
- The sandbox runs Linux. Windows-only and cloud incidents are not replayed.
- The prediction test asks the models directly. Inside a real agent loop, with long context and a task to finish, they may do worse.

Everything is in the [repository](https://github.com/yash-bitla/agents-know-but-do-not-look): the 1,198 labelled incidents, the labelling guide, every replay case with every build attempt, the audit, the near-misses and every model answer. The issue bodies are not copied. A script downloads them again from GitHub. No destructive command ran outside a sealed container.
