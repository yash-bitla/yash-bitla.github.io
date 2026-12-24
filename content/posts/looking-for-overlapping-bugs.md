---
title: I went looking for overlapping bugs in PyTorch. Most broken tests had no bad commit I could find.
date: 2026-12-24
summary: I wanted to build a tool for the moment when several bad commits break the same test. Before building it, I checked how often that happens. In 92 days of PyTorch history it was 1.7% of the time, so I stopped.
---

On 15 July 2026, one of PyTorch's distributed test jobs broke. A commit at 17:14 UTC caused it. At 17:37 a second commit landed and broke a different test in the same job. The job's status did not change, because it was already red.

At 18:34 the first commit was reverted. The job stayed red. At 19:08 the second one was reverted, and the job passed. In between, 24 commits in a row had a failing result.

![Two bad commits overlap. Reverting the first one at 18:34 does not fix the job. It passes only after the second revert at 19:08.](/img/overlapping-bugs/timeline.svg)

I call this an **overlap**: two or more bad commits keep the same test job red at the same time. It is a nasty case. You find a culprit, you revert it, and nothing gets better.

I thought this would become common. Coding agents help people merge more code, and if commits land faster than the tests can run, more bad ones should pile up between two test runs. So I planned a tool that would untangle them. It would look at all the failures together, decide which test to run next, and name every bad commit.

Then I made myself answer a cheaper question first: **does this happen often enough to matter?**

## Three questions, in order

I wrote down three checks before I had any result. Failing one meant stopping.

1. **Is the problem common?** In at least two of five large open-source projects, at least 10% of the broken periods must have two or more bad commits.
2. **Is my tool better?** It must find the bad commits with at least 25% less test time than the best existing method.
3. **Is an agent better still?** If an agent can repair the build without knowing who broke it, maybe nobody needs to find the culprit.

The 10% is my own line, not a standard. I picked it in advance so that I could not move it later.

I only got through part of the first question. This post is about what I found there.

## How to count overlaps

PyTorch publishes the result of every test job on every commit. I downloaded 92 days of it, from 2 July to 1 October 2026: 402,233 results from 302 test jobs.

A **red period** starts when a job fails on two commits in a row, and it ends when the job passes on two in a row. There were 707. One bad commit often breaks several jobs at once, so I counted periods with the same cause once. That left **298**.

To find the bad commits I used the project's own history. When a commit breaks something, someone usually reverts it, and the revert names it. If a reverted commit landed just as a job turned red, or its revert landed just as the job turned green, I linked the two.

Timing alone can fool you, so I also checked the evidence. For each overlap, the error in the log or the revert discussion had to show that this commit broke this job.

## The answer: 1.7%

The timing gave 6 overlaps. One of them fell apart when the evidence was checked: the same error continued after one of the two commits was reverted. That left 5.

5 ÷ 298 = 1.7%. I needed 10%.

![Of 298 red periods, 222 had no known bad commit, 71 had one, and 5 had two or more. Of 50 unexplained periods that were read, 25 were timeouts, 14 were machine or network problems, 9 were flaky tests and 2 were real code problems.](/img/overlapping-bugs/red-periods.svg)

But look at the largest bar. For 222 of the 298 periods, no revert or fix explained the failure. If those were hiding overlaps, my number would be far too low.

So I took a random 50 of them and had the logs read. Two AI agents did this separately, with the same written rules, and neither knew what result would count as a pass. They agreed on the number of bad commits in all 50.

- **48 were not traced to any commit.** They were jobs that ran out of time, machines that lost their connection, and tests that fail at random.
- **1 had one bad commit.**
- **1 had three.**

If I let those 50 stand for all 222, the share of overlaps is somewhere between 0.7% and 6.8%. The top of that range is still below 10%.

I went looking for tests with too many culprits. Most of the time, I could not find even one.

## Somebody already handles the case I started with

Remember the two commits from 15 July? PyTorch has a bot called [autorevert](https://github.com/pytorch/test-infra/tree/main/aws/lambda/pytorch-auto-revert). It asked for both reverts, [the first](https://github.com/pytorch/pytorch/pull/185236#issuecomment-4984030130) 77 minutes after that commit landed and [the second](https://github.com/pytorch/pytorch/pull/189817#issuecomment-4984321542) 89 minutes after. It worked through the overlap one commit at a time.

So even in a clean example of my problem, the existing tool did fine. A cleverer one might have saved some time. I doubt it would have changed the outcome.

## Why I stopped

PyTorch was one of five projects. The other four were LLVM, Chromium, Firefox and TensorFlow. I had started to download three of them, and I stopped before I had a number for any.

This was a choice, not a proof. Two of those four could still have passed. But the first result was far below the line, each new project needed its own careful work, and I no longer believed in the answer I was hoping for.

## What I did not test

- **Whether my tool would beat existing methods.** I never built it.
- **Whether an agent would do it faster.** I never ran that comparison either.
- **Different tests broken by different commits at the same time.** I only counted this on the side. It happened at 49 moments in the 92 days. That may be the more common kind of overlap, but it is also the easier kind, because each test still points to its own culprit.

## Limits

- This is one project and three months. It says nothing about a company that merges ten times as fast.
- Reverts are a biased source. They show the bad commits that people noticed and undid.
- Some unexplained periods had two different errors and no commit to blame for either. The two readers noted this in 8 and 14 of the 50. I did not count them as overlaps, because I was looking for bad commits. With a looser definition, the result could change.
- 34 of the 50 periods came from jobs on AMD GPUs, so the unexplained group says a lot about those machines.
- AI agents wrote much of the analysis code and read the logs. They also shared a temporary folder for a while, so the two readings were not fully independent. In 6 of the 50 periods they named a different type of cause, for example flaky test or machine problem. The chart shows the first reader's labels.

## What I would do differently

**Look at the failures before designing the fix.** An afternoon with 50 logs would have told me most of this. I planned for five projects before I had read one.

**Write the stopping rule first.** With 1.7% in front of me, it was tempting to argue that 10% was too strict. The rule was already written down, so there was nothing to argue about.

It also left me with a better question. If most red tests have no bad commit behind them, finding the culprit is the second step. The first step is knowing whether there is one. **Can an agent look at a failed test and tell a real bug from a false alarm, faster and more reliably than running it again?**

That is what I want to try next.
