---
title: Which code changes can skip human review? I tested four rules on 15,687 PyTorch changes.
date: 2026-12-26
summary: Teams that write code with AI are looking for changes nobody has to review. I replayed four common rules on eleven months of PyTorch history. Small changes were safer. Avoiding sensitive files made no difference.
---

AI agents made writing code cheaper. Somebody still has to read it.

Two Harvard economists measured what that does to a team. They followed [655 software firms](https://fion.ac/jellyfish.pdf) and found that after a firm adopted coding agents, the time from asking for a review to merging the change went up by 56.1%. Finished issues went up by 13.7%, a gain that just missed statistical significance. More code went in, and much of it waited in a queue.

One way out is to stop reviewing everything. Pick the changes that look safe, let tests and an AI reviewer check them, and keep people for the rest. That only works if you can tell which changes are safe, so I took the rules teams use for this and ran them against changes that later had to be undone.

## What teams do today

Meta has the largest system I found described in public. It scores the risk of each change and lets low-risk ones land without a person. [Meta reports](https://arxiv.org/abs/2605.30208) more than 535,000 changes reviewed this way, with a third of the revert rate of its other changes. The paper also says this is not a causal estimate. The system picks safer changes, so they should be reverted less often.

Rootly, which makes incident management software, [looked at its own habits first](https://rootly.com/blog/when-should-ai-be-allowed-to-approve-a-pull-request). Of 3,661 merged changes, 90.5% were approved without a written comment from a human reviewer. For a lot of teams the choice may be between a quick approval and no approval.

Whether review prevents bad changes at all is less settled than I expected. A [December 2026 study](https://siddhantkhare.com/writing/what-happens-after-an-agent-pull-request-merges) of 200 open-source projects compared AI-written changes with and without a human review. Those with a review went bad 0.9 points less often, with a 95% range from 3.8 points less to 2.1 points more. That range includes no difference.

Many of the policies I read start from simpler rules than Meta's: the change is small, it only touches documents or tests, or it stays away from sensitive files. I could not find a public test that compared them.

## Replaying the rules on PyTorch

PyTorch suits this because it undoes changes often and usually writes down why. Between 1 January and 26 November 2026, 15,687 changes landed on its main branch. Within 28 days, 1,586 of them were reverted.

A revert does not always mean a bug. Some were merged by mistake, and some were removed only because a neighbouring change had to go. I kept the ones where the change broke something: a build, a test, an internal check at Meta, or behaviour for users. I left out 151 where the message gave no usable reason. That left **1,253 defects**, or 8.0% of all changes.

Then I asked each rule the same question. If PyTorch had used it, how many of those 1,253 would have skipped human review?

![For each rule, the share of changes that skip review next to the share of defects let through. The two bars are almost equal for the rule about sensitive files.](/img/skip-review/rules.svg)

A useful rule skips many changes and lets few defects through. To compare them, divide the second number by the first. For small changes that is 27.5 ÷ 48.1 = 0.57. A rule that picked changes at random would score 1.0.

| Skip review if the change | Changes skipped | Defects let through | Score (95% range) |
|---|---:|---:|---:|
| has at most 50 changed lines | 48.1% | 344 of 1,253 | 0.57 (0.52–0.63) |
| has only documents and tests | 20.2% | 110 of 1,253 | 0.43 (0.35–0.52) |
| touches no sensitive file | 79.3% | 1,011 of 1,253 | 1.02 (0.99–1.05) |
| is small and touches no sensitive file | 36.3% | 251 of 1,253 | 0.55 (0.49–0.62) |

I wrote down the rules, the definition of a defect and the pass mark before I downloaded the changed files or sorted the revert reasons.

## Avoiding sensitive files did not help

By "sensitive" I mean build scripts, dependencies, CI configuration, developer tools, and the code that loads saved models. Skipping review for everything else scored 1.02. You would do as well by flipping a weighted coin.

The folders explain part of it. Changes to the `.ci` folder were undone for a defect 11.4% of the time, and changes to `.github` only 5.0%. One label covers both. And 81% of the defects came from changes that touched nothing on the list.

I would not delete the list because of this. It exists for rare, serious failures such as a leaked key or a broken release, and a revert count treats those the same as a failed lint check. A different list could also do better than mine. What the result does tell me is that "it stays away from the scary folders" is a poor reason to skip review.

## Small is safer, up to a point

| Changed lines | Undone for a defect |
|---|---:|
| 0–10 | 3.3% |
| 11–50 | 5.6% |
| 51–200 | 9.4% |
| 201–500 | 12.5% |
| over 500 | 14.9% |

The risk climbs at every step, and it never gets close to zero. The 50-line rule would have let 344 defects through in 330 days, about one a day.

Documents alone were a different story. Out of roughly 354 changes that touched nothing else, one was undone for a defect. The catch is that 354 is 2% of the total. The safest rule here saves almost no reviewing time.

I made this table, and the one in the next section, after I had seen the main result, so I trust them less.

## For big features, review the plan

So far this is about what to skip. I care more about the other end: the feature that touches half the repository.

| Areas of the code touched | Undone for a defect |
|---|---:|
| 1 | 7.7% |
| 2 | 9.3% |
| 3 or more | 15.3% |

Wide changes are usually long ones too. When I compared changes of similar size, the pattern was weaker and uneven.

For a feature like that, I think the review that matters most happens before the code, on the tech spec or the PRD, the document that sets the scope and the requirements. Once the pull request is open, the reviewer has hundreds of lines to get through and the big decisions are already built in. They can catch a missing check. It is late to ask whether the feature should work this way. Changing the scope in a document costs a paragraph.

Spec review can also turn into a formality. Everyone approves the document, nobody argues with it, and the first real discussion starts in the pull request. A [study of 88,052 pull requests](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.84) is a useful warning here: changes that came with a spec did not have fewer defects. In that study 97.5% of the "specs" were links to an issue or a ticket, and it could not tell which were written before the code. So it does not test the kind of review I am describing. It does suggest that having a document is not enough.

PyTorch's data cannot settle this either. It shows that wide changes fail more often. It says nothing about whether a better spec would have saved them.

## The policy I would start with

1. **Documents only:** no human review. Automated checks are enough.
2. **Small changes:** a quick human look, with an AI reviewer first. Keep the person until your own numbers say otherwise.
3. **Sensitive files:** always a person who knows that area, because of how bad a failure could be.
4. **Large or wide changes:** agree on the spec before anyone writes code, and name the person who has to challenge it. The code review then checks the code against the spec.

Then measure it. Take the changes that later had to be undone or fixed, work out what share of them your rule let through, and divide by the share of all changes it skipped. If the score is near 1.0, your rule is a coin toss.

## How far to trust this

This is one project, and an unusual one: some of its defects show up only in Meta's internal tests. Reverts also miss bugs that someone fixed with a second change. Size may affect the count itself, because a small change can be easier to undo than a large one.

PyTorch's [merge rules](https://github.com/pytorch/pytorch/blob/main/.github/merge_rules.yaml) name who must approve which files, so most of these 1,253 defects had probably been through review already. My test shows where a rule would have sent them. It cannot show that a person would have caught them.

I used AI agents to write the analysis code and to sort 991 of the revert reasons. A bot had made the other 595 reverts, and I counted all of those as defects. A second AI reader labelled 100 of the reasons without seeing the first answers, and they agreed on 97. For the changes that were not reverted, I used a random sample of 3,000 and scaled it up.

The [code, labels and data](https://github.com/yash-bitla/review-rules) are on GitHub, so you can check the numbers or try your own rule.
