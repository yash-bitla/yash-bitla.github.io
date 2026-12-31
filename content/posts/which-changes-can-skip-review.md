---
title: Which code changes can skip human review?
date: 2026-12-26
summary: I replayed four common rules on 15,687 PyTorch changes. Only documents looked safe enough to skip review. Small changes were safer, and avoiding sensitive files made no difference.
---

Of the kinds of change I tested, I would let only one skip human review: a change that touches nothing but documents. Small changes are safer than large ones, but they still break things often enough that I would keep a person on them. Staying away from sensitive files, a rule that sounds sensible, did no better than chance.

That comes from replaying four common rules on 15,687 changes to PyTorch and counting how many of the changes that broke something each rule would have waved through.

## The policy I would start with

1. **Documents only:** no human review. Automated checks are enough.
2. **Small changes:** a quick human look, with an AI reviewer first. Keep the person until your own numbers say otherwise.
3. **Sensitive files:** always a person who knows that area, because of how bad a failure could be.
4. **Large or wide changes:** agree on the spec before anyone writes code, and name the person who has to challenge it. The code review then checks the code against the spec. This step is my opinion more than a result. Changing the scope in a document costs a paragraph, and by the time the pull request is open the big decisions are already built in.

Then measure it on your own history. Take the changes that later had to be undone or fixed, and work out what share of them your rule let through. Divide that by the share of all changes it skipped. A rule that picks changes at random scores 1.0, and lower is better.

## Why skip review at all

AI agents made writing code cheaper, and somebody still has to read it. Two Harvard economists followed [655 software firms](https://fion.ac/jellyfish.pdf) and found that after a firm adopted coding agents, the time from asking for a review to merging the change went up by 56.1%.

Meta already lets low-risk changes land without a person. It [reports](https://arxiv.org/abs/2605.30208) more than 535,000 changes handled this way, with a third of the revert rate of its other changes. The paper says this is not a causal estimate, since the system picks safer changes to begin with.

Many of the policies I read start from simpler rules: the change is small, it only touches documents or tests, or it stays away from sensitive files. I could not find a public test that compared them.

## Replaying the rules on PyTorch

PyTorch undoes changes often and usually writes down why. Between 1 January and 26 November 2026, 15,687 changes landed on its main branch, and 1,586 of them were reverted (undone by a later commit) within 28 days.

A revert does not always mean a bug. I kept the ones where the change broke something: a build, a test, an internal check at Meta, or behaviour for users. I dropped merges by mistake, changes removed only because a neighbouring change had to go, and 151 reverts with no usable reason. That left **1,253 defects**, or 8.0% of all changes.

If PyTorch had used each rule, how many of those 1,253 would have skipped human review?

![For each rule, the share of changes that skip review next to the share of defects let through. The two bars are almost equal for the rule about sensitive files.](/img/skip-review/rules.svg)

A useful rule skips many changes and lets few defects through. For small changes the score is 27.5 ÷ 48.1 = 0.57.

| Skip review if the change | Changes skipped | Defects let through | Score (95% range) |
|---|---:|---:|---:|
| has at most 50 changed lines | 48.1% | 344 of 1,253 | 0.57 (0.52–0.63) |
| has only documents and tests | 20.2% | 110 of 1,253 | 0.43 (0.35–0.52) |
| touches no sensitive file | 79.3% | 1,011 of 1,253 | 1.02 (0.99–1.05) |
| is small and touches no sensitive file | 36.3% | 251 of 1,253 | 0.55 (0.49–0.62) |

I wrote down the rules, the definition of a defect and the pass mark before I downloaded the changed files or sorted the revert reasons. The breakdowns below came after I had seen this result, so I trust them less.

## Small is safer, up to a point

| Changed lines | Undone for a defect |
|---|---:|
| 0–10 | 3.3% |
| 11–50 | 5.6% |
| 51–200 | 9.4% |
| 201–500 | 12.5% |
| over 500 | 14.9% |

The risk climbs at every step, and even the smallest changes are not close to zero. The 50-line rule would have let 344 defects through in 330 days, about one a day. That is why I keep a person on small changes.

Documents alone were different. Out of roughly 354 changes that touched nothing else, one was undone for a defect. The catch is that 354 is about 2% of the total, so the safest rule here saves almost no reviewing time. Adding tests to the rule skips far more, but it lets 110 defects through.

## Avoiding sensitive files did not help

By "sensitive" I mean build scripts, dependencies, CI configuration (the automated checks that run on each change), developer tools, and the code that loads saved models. Skipping review for everything else scored 1.02, no better than picking changes at random.

The folders explain part of it. Changes to the `.ci` folder were undone for a defect 11.4% of the time, and changes to `.github` only 5.0%. One label covers both. And 81% of the defects came from changes that touched nothing on the list.

I still keep the list in my policy. It exists for rare, serious failures such as a leaked key or a broken release, and a revert count treats those the same as a failed lint check. A different list could also do better than mine. But a change is not safe to skip only because it avoids those files.

## How far to trust this

This is one project, and an unusual one: some of its defects show up only in Meta's internal tests. Reverts miss bugs that someone fixed with a second change. Size may affect the count itself, because a small change can be easier to undo than a large one.

The test also cannot show that a person would have caught these defects. PyTorch's [merge rules](https://github.com/pytorch/pytorch/blob/main/.github/merge_rules.yaml) name who must approve which files, so most of the 1,253 had probably been through review already. Whether review prevents bad changes at all is less settled than I expected. In a [December 2026 study](https://siddhantkhare.com/writing/what-happens-after-an-agent-pull-request-merges) of AI-written changes in 200 open-source projects, those with a human review went bad 0.9 points less often, with a 95% range from 3.8 points less to 2.1 points more. That range includes no difference.

I used AI agents to write the analysis code and to sort 991 of the revert reasons. A bot had made the other 595 reverts, and I counted all of those as defects. A second AI reader labelled 100 of the reasons without seeing the first answers, and they agreed on 97. For the changes that were not reverted, I used a random sample of 3,000 and scaled it up.

The [code, labels and data](https://github.com/yash-bitla/review-rules) are on GitHub, so you can check the numbers or try your own rule.
