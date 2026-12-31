---
title: Living on 5,000 API calls a day
date: 2026-12-31
draft: true
summary: I simulated a service that depends on someone else's API. Without retries it nearly stopped, and the circuit breaker was worth having for a different reason than the one I built it for.
---

If your service depends on an API that gives you 5,000 calls a day, count finished jobs before you count calls. A job that needs 17 calls and gets 16 has spent quota and failed anyway. In my simulations, retries took the day from 59 finished jobs to 205. A circuit breaker, which is meant to save calls, saved almost none and helped in another way.

The service keeps event listings fresh for 30 cities. The events come from an upstream API, meaning one that somebody else runs. I never called the real one. I wrote a local copy with the limits that Ticketmaster documents for its Discovery API: 5,000 calls a day and 5 calls a second. Then I simulated whole days with a fake clock and made-up events. The copy could fail on command.

## One failed call in five

Results come in pages, so refreshing one city takes about 17 calls on average. If any of them fails, the refresh fails.

I made one call in five fail for a whole day. Each call then had an 80% chance of working. The chance that 17 in a row all work is 0.8^17, or 2.3%.

Without retries, 59 refreshes worked and 659 failed. That is 59 ÷ 718 = 8%. It is above 2.3% because 17 is an average, and smaller cities need fewer calls. On average, the data was 10.16 hours old.

With up to four attempts for each call, 205 refreshes worked and 5 failed. The average age dropped to 2.07 hours.

I expected retries to help. I did not expect the version without them to be this bad.

Retries are not free. In my copy a failed call still uses quota, which is my assumption, because the Ticketmaster documents do not say. So every retry has to come out of the same daily budget as every other call. Otherwise a bad hour for the upstream can use up the rest of your day.

## The breaker saved 60 calls

A circuit breaker stops calling an API that keeps failing. Now and then it sends one call, a probe, to see if the API is back. The usual reason to add one is to stop wasting calls.

I simulated an outage of about two hours, four times, with a different end time each run. These are the averages:

| Client | Failed calls | Time to recover |
|---|---:|---:|
| Retries only | 84 | 33.3 min |
| Retries and breaker | 24 | 3.3 min |

The breaker saved 84 − 24 = 60 calls. Out of 5,000, that is 1.2%. My service only wakes up once an hour, so it did not have many calls to waste.

What it did improve is recovery, so it was worth having for a different reason than the one I built it for. Without the breaker, the service learns that the API is back at its next hourly run. With it, I start the next run as soon as a probe is due, and probes are never more than about five minutes apart. That link between the probe and the schedule is what makes the difference. A breaker that only blocked calls would still wait for the hour.

Read the 3.3 as "within about five minutes". All four runs gave the same 3.3, because my end times were 15 minutes apart and so landed at the same point between two probes. The average age of the data over the day hardly changed either, from 1.70 to 1.62 hours. Nobody can refresh during an outage.

## A simple timer did as well as my budget

Refreshing all 30 cities costs about 550 calls. Doing that every hour would take 550 × 24 = 13,200 calls, so something has to wait.

I wrote a budget for this. Each hour it takes the calls that are left, keeps some in reserve, and spreads the rest over the time until the quota resets. Then it picks the cities where a refresh is worth the most per call, based on the city's weight, how old its data is, and what it costs to refresh.

I compared it with a timer that refreshes everything every three hours. This is the average age of the data:

| Daily quota | Every 3 hours | Budget |
|---:|---:|---:|
| 5,000 | 1.52 h | 1.59 h |
| 2,500 | 4.43 h | 3.26 h |

At the normal quota, the timer was slightly better. If your quota and your workload are stable, you can work out the interval by hand and skip the budget.

The budget only paid off when I cut the quota in half. The timer kept its old pace and ran out of calls. The budget slowed down by itself.

All of this comes from one simulated workload, and a real API can fail in ways my copy does not. The [code and the simulations](https://github.com/yash-bitla/event-discovery-service) are on GitHub if you want to try your own limits. The same project also gave me [a load test that measured the wrong program](/blog/the-load-test-was-wrong/).
