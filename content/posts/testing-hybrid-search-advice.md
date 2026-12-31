---
title: I tested the standard RAG recipe. About half held up.
date: 2026-10-08
summary: Vector search helped on both of my datasets. Fusion helped only after I tuned it. Two general-purpose rerankers gave no measurable gain on the one dataset where I tried them.
---

RAG means that you search your documents first, then give the best matches to a language model so it can answer from them. If you ask how to build the search part, you get the same recipe almost everywhere: add vector search to keyword search, fuse the two rankings, then put a reranker on top.

I built that pipeline one step at a time and measured each step. Vector search helped a lot. Fusion in its usual form did not help, and a tuned version helped a little. The rerankers gave no gain I could measure. That last result is the narrowest one: it comes from one dataset, 300 scientific claims, and two general-purpose rerankers.

The code and results are in [hybrid-retrieval-engine](https://github.com/yash-bitla/hybrid-retrieval-engine).

## How I measured

I used two datasets from the [BEIR](https://github.com/beir-cellar/beir) benchmark. **SciFact** has 300 scientific claims to match against 5,183 paper abstracts. **FiQA** has 648 finance questions to match against 57,638 forum answers.

The score is nDCG@10. It looks at the first ten results and runs from 0 to 1. It is higher when the right documents are nearer the top.

Many of the differences below are small, so I compared the two systems query by query, on the same queries. This is a paired test. The average scores alone were too noisy to separate systems that were 0.02 apart. When I say a difference is significant, I mean that its 95% interval in the paired test does not include zero. I ran several of these tests without correcting for the number of them, so treat the ones close to zero with some care.

As a check on my code, my keyword search scores 0.660 on SciFact and 0.236 on FiQA. The BEIR paper reports 0.665 and 0.236.

## Step 1: vector search

**The advice:** do not rely on keywords alone.

Keyword search here is BM25, a classic formula that scores a document by the query words it contains, with more credit for rare words. Vector search, also called dense retrieval, uses a model to turn each text into a list of numbers, so that texts with similar meaning land close together. I used a small model, `bge-small-en-v1.5`.

**What happened:** vector search won on both datasets. It went from 0.660 to 0.713 on SciFact, and from 0.236 to 0.403 on FiQA. Both gains are significant. The cost is time: 7 to 9 ms for a typical query, against under 1 ms for BM25.

**What to do:** start here. It was the largest gain of the three steps. You may not need an approximate vector index yet, either. On FiQA, one made the whole query only 13% faster, because most of the time goes into turning the query into a vector.

## Step 2: fusion

**The advice:** run both searches and merge the rankings with reciprocal rank fusion (RRF). RRF gives each document points for its position in each list and adds them up. It ignores the original scores, so there is almost nothing to set up.

**What happened:** this is the change in nDCG@10 against vector search alone.

| Fusion | SciFact | FiQA |
|---|---|---|
| RRF | -0.009 (not significant) | -0.054 (significant) |
| Tuned weight | +0.018 (significant) | +0.009 (significant) |

RRF made no measurable difference on SciFact and was worse on FiQA. It gives both searches an equal vote. On FiQA, BM25 is far behind, so I read the loss as the weaker search pulling good results down.

The second row is a weighted sum of the two scores. I tried 11 weights on separate training queries and kept the best one: 70% vector search for SciFact, 80% for FiQA. That beat vector search on both, by a small margin. I had expected a bigger jump from hybrid search.

Fusion also found more of the right documents on SciFact. The share of them in the top 100 went from 94.2% to 96.8%. On FiQA it stayed at 69.6%.

**What to do:** if one of your searches is much weaker than the other, do not give them equal votes. Tune the weight on queries that you keep apart from your test set, and expect a small gain.

## Step 3: the reranker

**The advice:** take the top results and let a slower model put them in a better order. A reranker reads the query and one candidate document together and gives the pair a score.

**What happened:** I ran two rerankers on top of the tuned fusion, on SciFact only. The small one has 23M parameters and the large one has 278M. Each one reranked the top 10, 20, 50 or 100 results.

![nDCG@10 against P95 latency on SciFact for two rerankers at four depths. Both lines fall as depth grows. Only the large reranker at depth 10 is above the line for no reranker.](/img/scifact-rerank.png)

*The dashed line is the pipeline with no reranker. The chart shows P95 latency, the time that 95% of queries stay under. The table shows the median.*

| Reranker | Depth | Change in nDCG@10 | Median latency |
|---|---:|---|---:|
| None | | (0.731) | 11.1 ms |
| Small | 10 | -0.020 (not significant) | 62 ms |
| Small | 100 | -0.041 (significant) | 443 ms |
| Large | 10 | +0.003 (not significant) | 312 ms |
| Large | 100 | -0.021 (not significant) | 2,635 ms |

The small reranker scored lower at every depth, and the loss was significant at 20, 50 and 100. It took 6 to 40 times as long as no reranker (62 / 11.1 = 5.6 and 443 / 11.1 = 40).

The large one made no significant difference at any depth. It took 28 to 237 times as long (312 / 11.1 = 28 and 2,635 / 11.1 = 237). With 300 queries I cannot rule out a small gain. At its best depth, the interval runs from -0.018 to +0.023.

For both models, the average score fell each time I gave them more candidates. I tested each depth against no reranker, and did not test the depths against each other, so I would read that as a pattern in this data. More good documents were there to find, since the top 100 held 96.8% of them.

My best guess is that general-purpose rerankers do not suit scientific claims. I did not test that. A reranker trained for the domain, or a different set of documents, could give a different answer.

**What to do:** measure a reranker on your own queries before you ship it, and measure the time it adds. Treat my result as one data point about rerankers, and not as a general rule.

All of this is one embedding model on one laptop, so the exact times will differ on your hardware. The commands to rerun it are in the [repository](https://github.com/yash-bitla/hybrid-retrieval-engine). If you get a different answer on your own data, I would like to hear about it.
