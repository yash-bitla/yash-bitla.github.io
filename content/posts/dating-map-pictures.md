---
title: How old is this map? I ran my map time machine backwards to find out.
date: 2026-12-31
image: /img/dating-map-pictures/works.png
image_alt: A map picture of Mumbai next to three drawings of the same place on different days, and a curve with its lowest point in December 2020
summary: A street map picture has no date on it, but the streets and buildings give it away. I used the edit history of OpenStreetMap to read the date from the picture alone.
---

Take a screenshot of a street map and remove the date. Can you tell how old it is?

You could, if you knew the place well. You would remember that the blue house went up in 2015 and the school came later. If the picture shows the house but not the school, you have your answer.

OpenStreetMap has that kind of memory for the whole world, because it keeps old versions of what its volunteers draw. In my last post I used it to build [a map time machine](/blog/map-time-machine/): pick a date, and see Los Angeles or Mumbai as the map showed it on that day. This time I ran the machine backwards. You give it a picture, and it gives you the date.

## Every edit is a clue

In the last post I wrote about Venice, Los Angeles. On 1 April 2016 the map had 467 buildings there, and a month later it had 6,178. So if a map picture of Venice shows houses on every block, it cannot be from 2015.

That is one clue. A city gets thousands of them: a new footpath, a park with a corrected edge, a road that moves up a class. Each one rules out some days. Put them together, and a picture with no date on it starts to look like a clock.

People leave map pictures like this in reports, slides and old web pages, often with no date. The map itself can tell you how far to trust them.

## Draw the past until it matches

I could have trained a model to guess the year from the look of the map. But I already had the full history of both cities, so I could do something simpler: draw the past and see which day looks the same.

1. **Take the history of the place.** Every road, building and park, with the dates when it was on the map.
2. **Draw the place on many days.** First a drawing for every 45 days since 2008, then smaller steps around the days that fit best. That is about 200 drawings.
3. **Compare each drawing with the picture** and count what does not fit.
4. **Pick the day with the smallest mismatch.** The days that fit almost as well form a date range.

![A map picture of Ghatkopar, Mumbai, next to the same place drawn for January 2011, December 2020 and November 2026. Below, the mismatch for each day drops in early 2020 and rises again in 2021. The picture was saved on 11 December 2020 and the answer is 20 December 2020.](/img/dating-map-pictures/works.png)

The Internet Archive saved this picture of Ghatkopar, Mumbai, on 11 December 2020. The program looked at the picture alone and said 20 December 2020.

The blue line is my favourite part. In 2011 the map was almost empty, so nothing fits. The line falls as the drawing starts to match the picture, and it rises again when later edits change the place. The date is at the bottom of the valley.

*Map pictures and data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), saved by the [Internet Archive](https://web.archive.org/), history from [ohsome](https://ohsome.org/copyrights).*

## A drawing is not a screenshot

My drawings are plain. A real map picture has street names, icons and its own colors, and none of those should decide the date. Three ideas deal with that:

- **The picture brings its own colors.** The program never learns a map style. For each day it finds the colors that make the drawing fit best, so a map with purple roads works as well as one with yellow roads.
- **One wrong pixel counts only so much.** A street name covers part of the map with black letters. They look equally wrong on every day, so they cancel out.
- **One corner cannot decide alone.** I split the picture into small squares and limit how much each one can say against a day. The answer has to come from many places at once.

There is no AI model in it, so there is nothing to train, and I can see why it picked a day.

## How well does it work?

I tested it on 100 pictures of places it had not seen, 65 in Los Angeles and 35 in Mumbai. All are real map images of openstreetmap.org that the Internet Archive saved between 2013 and 2026, so I know the day each one was saved.

| 100 real pictures | Median error |
|---|---:|
| **Draw and compare** | **44 days** |
| Compare the buildings only | 223 days |
| Always guess the same date | 964 days |

So for a typical picture, out of almost 19 possible years, it lands within about six weeks. 65 of the 100 answers were within 90 days, and 35 were within 30.

The buildings-only version is a simpler search that ignores roads, parks and everything else. Its error is five times as large, so the smaller clues are worth the work.

## Los Angeles is harder

The two cities did not do equally well:

| | Pictures | Median error |
|---|---:|---:|
| Mumbai | 35 | **28 days** |
| Los Angeles | 65 | 84 days |

I do not know the full reason, but one weakness is easy to see on the coast:

![A map picture of Hermosa Beach, Los Angeles, saved in April 2015. The drawing for that day has the land in the color of the sea. The program answered September 2018.](/img/dating-map-pictures/fails.png)

This picture of Hermosa Beach is from April 2015, and the program said September 2018. OpenStreetMap stores the coast as a line and not as an area of water, so my history has no shape for the sea. The program has to work out from the colors which empty ground is water and which is land. Here it got that wrong. It painted the beach town blue, and the correct year no longer looked correct.

A proper sea shape is the first thing I would add.

## What it cannot do yet

- **It has to know the place.** You tell it where the picture is, and it tells you when.
- **Quiet places have no clock.** If nobody edits a neighbourhood for a year, every day of that year gives the same picture.
- **Some answers are far off.** 8 of the 100 missed by more than a year, and the date range held the saved date for 68 of them. I built that range to hold it 80% of the time, so it is too sure of itself.
- **I tested one kind of map.** All pictures were OpenStreetMap's own, in two cities. I have not tried a photo of a paper map or a map from another company.

I measure against the day when the archive saved the picture. The map in it can be a little older. That does not explain every miss, because 37 answers are more than 30 days *after* the saved date.

I like that no one planned this. Volunteers fixed their streets one edit at a time, and together they left a clock behind. When I searched in December 2026, I found no other tool that reads it from a picture. If you know one, please tell me.

You can [play with the time machine](https://yashbitla.com/map-time-machine/) in your browser. The [code and all results](https://github.com/yash-bitla/map-time-machine/tree/main/detective) are on GitHub.
