---
title: I load tested the wrong program
date: 2026-10-09
summary: My load test said the service broke at 350 requests a second. The service was fine. The program that sent the requests could not keep up, and a second small client showed it.
---

My load test said the service broke at about 350 requests a second. It was wrong. The program that sent the requests had run out of speed, and I was reading its delay as the server's.

With the test fixed, the same service handled 400 requests a second with no errors and topped out near 600. With a cache in front of the database it handled 1,200, and I stopped there without finding its limit.

## The clue was a number that did not move

The service answers one question: which events are near this place, in this date range? It is a Python API in front of a PostgreSQL database. I wanted to know how much a Redis cache would help, so I ran the same load with the cache and without it.

Both broke at about 350.

That is strange if you stop to think about it. A cache lets most requests skip the database. If the database was the slow part, the cache should have raised the limit. If the API was the slow part, more API processes should have raised it. I added more, and the limit stayed where it was.

I had changed the service twice and the result had not reacted. The one thing I had not changed was the test.

## Asking the server a second time

My load generator was a single Python process. I replaced it with four that share the work, and the false limit went away.

In December I went back to see what had really happened. I ran the old single sender again, and next to it I ran a second, very small client. It sent one request at a time, about nine a second, to the same server at the same moment.

At 350 requests a second, the two clients described two different servers:

![At 350 requests a second, the load test reports a typical response of 2,240 ms. A small second client, timing the same server at the same moment, gets 1.5 ms.](/img/load-test/two-clients.svg)

The server was answering in 1.5 ms. The load test said 2,240 ms and counted 2,809 errors. The rest of the time was spent inside the load test, a busy process that could not deal with its own answers.

The same thing happened when I doubled the API processes. At 400 requests a second the single sender got 263 good answers a second from four API processes and 253 from eight. Four senders got all 400.

## Two checks that are weaker than they look

When I fixed the test, I made it record how late each request was sent. That sounds like the right warning light, and it helps, but it missed most of this. At 350 requests a second, 99% of the requests left within 83 ms of their time. The seconds were lost after that.

The other obvious check is to point the load test at a server that does nothing. I tried it. The single sender handled 400 requests a second without an error, so it would have passed. My guess is that tiny, instant answers are much less work for the sender than real ones, but I did not test that.

The small second client is the check I trust now. It costs a few lines of code. If it disagrees with your load test, believe the small one and fix the big one.

## What the service can do

These are the results with four senders:

| Requests sent per second | Cache | Served per second | P95 latency | Errors | Sent late (P99) |
|---:|---|---:|---:|---:|---:|
| 400 | no | 400 | 27 ms | 0 | 1 ms |
| 400 | yes | 400 | 9 ms | 0 | 1 ms |
| 800 | no | 585 | 3,428 ms | 12,916 | 1 ms |
| 800 | yes | 800 | 10 ms | 0 | 1 ms |
| 1,200 | no | 341 | 6,251 ms | 51,536 | 998 ms |
| 1,200 | yes | 1,200 | 13 ms | 0 | 1 ms |

*Each row is 60 seconds of load after a 60-second warm-up, on a table of one million events. P95 means that 95% of the successful requests were faster than this. P99 is the same for 99% of all requests.*

Now the cache matters. Without it, the service falls behind somewhere below 800 requests a second. With it, 1,200 is fine. If I had believed the first result, I could have decided that the cache did nothing and removed it.

I would throw out one row. At 1,200 without the cache, requests left up to a second late, so the four senders were struggling too. That row describes my test again.

The API, the database, Redis and the senders all shared one laptop, so they competed for the same processor. About 85% of the searches were answered from the cache, because I built a workload where most searches repeat. Yours may not.

The [service and the load test](https://github.com/yash-bitla/event-discovery-service) are on GitHub.
