---
title: The tool I decided not to build
date: 2026-12-24
summary: I planned a tool for the moment when several bad changes break the same test. First I wrote down how common that had to be: 10%. In 92 days of PyTorch history I found 1.7%, so I stopped.
---

I had a tool planned, and I stopped before I built it. It was meant for the moment when several bad code changes break the same test at once. Before I had any result, I wrote down how common that had to be for the tool to be worth building: at least 10% of the times a test broke. In the first project I checked, PyTorch, I could show it for 1.7%.

## The idea

Large software projects run automatic tests on the changes that people merge. When a test fails, someone finds the change (the commit) that broke it and undoes it, which is called a revert. The test passes again and everyone moves on.

That gets harder with two bad changes. On 15 July 2026, a change merged into PyTorch at 17:14 UTC broke a group of tests that run together, called a test job. At 17:37 a second change broke another test in the same job. Nobody could see that from the job's status, because it was already failing.

At 18:34 the first change was reverted, and the job still failed. It passed only after the second revert, at 19:08.

![Two bad commits overlap. Reverting the first one at 18:34 does not fix the job. It passes only after the second revert at 19:08.](/img/overlapping-bugs/timeline.svg)

I call this an overlap. You find a culprit, you undo it, and nothing gets better.

I thought overlaps would become common. Coding agents help people merge more code, and if changes land faster than the tests can run, more bad ones should pile up together. My tool would look at all the failures at once, decide which test to run next, and name every bad change.

## The rule

The cheaper question was whether this happens often enough to matter. I wrote the rule before I had a number: in at least two of five large open-source projects, at least 10% of the broken periods must have two or more bad changes. If not, I stop.

The 10% was my own line, not a standard. I fixed it in advance so that I could not move it later.

## The result

I took 92 days of PyTorch's public test results, from July to the start of October 2026. After I counted failures with the same cause once, there were 298 broken periods. To find the bad changes, I matched the periods with later reverts and fixes, then checked the evidence for each possible overlap.

Five held up. 5 ÷ 298 = 1.7%. To reach 10%, I needed 30.

There was one good reason to doubt that number. For 222 of the 298 periods, I found no bad change at all. If those were hiding overlaps, 1.7% was far too low.

So I took a random 50 of the 222 and had two AI agents read the logs separately, with the same written rules. They agreed on the number of bad changes in all 50. In 48, they could not trace the failure to any change. The logs showed things like tests that ran out of time, machines that lost their connection, and tests that fail at random. One period had one bad change, and one had three.

If those 50 stand for all 222, the share of overlaps is somewhere between 0.7% and 6.8%. Even the top of that range is below my line.

## The part where I wanted to argue

With 1.7% in front of me, it was tempting to say that 10% was too strict. But I had picked 10% when I did not know the answer, and the rule was already written down. There was nothing to argue about.

The rule did not make the whole decision. PyTorch was one project of five, and I stopped before I had a number for any of the others. Two of the other four could still have passed. So stopping was a choice, not a proof. The first result was far below the line, each new project needed its own careful work, and I no longer believed in the answer I was hoping for.

My example from 15 July did not help the case either. PyTorch already has a bot, [autorevert](https://github.com/pytorch/test-infra/tree/main/aws/lambda/pytorch-auto-revert), and it asked for both of those reverts, [the first](https://github.com/pytorch/pytorch/pull/185236#issuecomment-4984030130) 77 minutes after the change landed and [the second](https://github.com/pytorch/pytorch/pull/189817#issuecomment-4984321542) 89 minutes after. A cleverer tool might have saved some time. I never built mine, so I cannot say how much.

## How far to trust the number

This is three months of one project, and it says nothing about a company that merges ten times as fast. Reverts only show the bad changes that people noticed and undid. AI agents wrote much of the analysis code as well as reading the logs, and the two readers shared a temporary folder for a while, so their readings were not fully independent. Of the 50 periods they read, 34 came from jobs on AMD GPUs, so that sample says a lot about those machines.

The definition matters too. In some of the 50, the readers saw two different errors with no change to blame for either (one reader noted 8 such periods, the other 14). I did not count those as overlaps. A looser definition could change the result.

## What I would do sooner

I would read the failures before designing the fix. An afternoon with 50 logs would have told me most of this, and I had planned for five projects before I read one.

Those logs also left me with a different question. My tool assumed that a broken test has a bad change behind it, and most of the time I could not find one. So can an agent look at a failed test and tell a real bug from a false alarm, faster and more reliably than running the test again?

That is what I want to try next.
