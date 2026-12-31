---
title: An equal share of the map is an unequal share of the work
date: 2026-10-09
summary: I gave an old drone planner better paths with half the turns, and it got no faster. Planning one route first and splitting it afterwards cut the finish time by 41% on average.
---

In 2020 my team built a drone route planner for a hackathon. It split the map into equal regions, one for each drone, and planned a path inside each region. Six years later I rebuilt it, and as a test I gave that old even split much better paths. The drones made half as many turns, and they finished no sooner.

What worked was changing the split. The new planner draws one route over the whole map first, and only then cuts it into flights. On average it finishes in 41% less time than the 2020 approach.

![Animated replay of a four-drone plan: coverage lanes over a city map, with a schedule chart below](/img/drone-demo.gif)

## Half the turns, same finish

The problem came from ISRO, the Indian space agency. Given an area, a fleet of drones, their battery range and the locations of charging stations, photograph the whole area in the shortest time. The clock stops when the last drone lands. Each station charges one drone at a time, so the others wait on the ground.

The path method we used in 2020 turns at almost every cell of the map, and a drone has to slow down to turn. My new planner flies straight lanes, like mowing a lawn, and it won easily. I assumed the win came from the lanes. To test that, I kept the even split and gave each drone straight lanes inside its region.

I ran three planners on 30 random areas, each with and without buildings to fly around. That makes 60 runs for each planner. These are the averages:

| Planner | Last drone lands | Turns |
|---|---:|---:|
| Even split, 2020 paths | 415 min | 607 |
| Even split, straight lanes | 420 min | 309 |
| One route, then split | 256 min | 139 |

The straight lanes helped on some areas and hurt on others, and the average barely moved. The drones flew about the same total distance as before, 330 km against 329 km. In my model charging time depends on distance, so they also needed about as much charging.

## Why the even split loses

An even split balances area. The goal is time.

Picture two regions of the same size. One is next to a charging station and the other is on the far side of the map. The far drone spends a large part of every battery flying out and back. It needs more flights and more charging, so it finishes last, and the last drone sets the score. Neater lanes inside its region do not make the region any closer.

## Route first, split second

The new planner turns the order around. This is an old idea from vehicle routing, called route-first, cluster-second.

1. **Route.** Ignore the drones and batteries. Plan one long tour of straight lanes over the whole area.
2. **Split.** Cut the tour into flights that each fit in one battery, including the trips from and to a station.
3. **Schedule.** Give the flights to the drones, longest first. Each drone lands where its charge will finish soonest, counting the queue.

No drone owns a region. When a drone is charged, it takes another flight that it can reach. If one corner of the map is expensive, the whole fleet shares that cost.

The new planner finished first on all 60 runs. The saving went from 10% on one area to 71% on another. The 41% is the average of those 60 savings, so every area counts equally. If you compare the average times in the table instead, you get 38%, because the slow areas weigh more.

The new planner changes the split and the schedule together, and I did not measure how much each one gives. When I swapped its careful split for a simple greedy one, it still saved about 36%. So I think most of the gain comes from dropping the fixed regions.

## Can you trust the race?

It is easy to win against your own old code. The 2020 original crashed in some cases and measured distance in degrees, so I re-implemented the approach with its bugs fixed and raced against that. All the planners use the same flight model and the same distances.

A separate checker also goes through every finished plan. It confirms that each cell is covered, each flight fits in its battery, no path crosses a building and no two drones share a charging pad. All the plans passed. The checker does use the same distance and flight-time code as the planners, so it would not catch a mistake there.

The areas are random polygons, not real survey sites. There is no wind, and drones are assumed to fly at separate altitudes so they never collide. I also cannot say how close the new plans are to the best possible. They average about 106% above my lower limit on the finish time, but that limit is loose, because it ignores turns and most of the flying to and from stations.

The code and the full results are in [drone-coverage-planner](https://github.com/yash-bitla/drone-coverage-planner).
