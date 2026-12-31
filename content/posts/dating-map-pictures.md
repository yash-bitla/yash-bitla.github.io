---
title: How old is this map?
date: 2026-12-31
image: /img/dating-map-pictures/works.png
image_alt: A map picture of Mumbai next to three drawings of the same place on different days, and a curve with its lowest point in December 2020
summary: A street map picture has no date on it, but the streets and buildings give it away. I used the edit history of OpenStreetMap to date 100 pictures, with a typical error of 44 days.
---

Take a screenshot of a street map and remove the date. Can you tell how old it is? If you know where it is, often yes. I wrote a program that dates a map picture from its streets and buildings alone. On 100 real pictures from Los Angeles and Mumbai, its median error was 44 days.

You could do it yourself if you knew the place well. You would remember that the blue house went up in 2015 and the school came later. If the picture shows the house but not the school, you have your answer.

OpenStreetMap has that kind of memory, because it keeps old versions of what its volunteers draw. In my last post I used it to build [a map time machine](/blog/map-time-machine/): pick a date, and see Los Angeles or Mumbai as the map showed it on that day. This time I ran the machine backwards. You give it a picture, and it gives you the date.

## Every edit is a clue

In the last post I wrote about Venice, Los Angeles. On 1 April 2016 the map had 467 buildings there, and a month later it had 6,178. So if a map picture of Venice shows houses on every block, it cannot be from 2015.

That is one clue. A city gets thousands of them: a new footpath, a park with a corrected edge, a road that moves up a class. Each one rules out some days.

## Draw the past until it matches

I already had the full history of both cities, so I did not train a model. The program draws the place as it was on about 200 different days since 2008 and compares each drawing with the picture. The day with the smallest mismatch is the answer. The days that fit almost as well form a date range.

![A map picture of Ghatkopar, Mumbai, next to the same place drawn for January 2011, December 2020 and November 2026. Below, the mismatch for each day drops in early 2020 and rises again in 2021. The picture was saved on 11 December 2020 and the answer is 20 December 2020.](/img/dating-map-pictures/works.png)

The Internet Archive saved this picture of Ghatkopar, Mumbai, on 11 December 2020. The program said 20 December 2020.

The blue line is my favourite part. In 2011 the map was almost empty, so nothing fits. The line falls as the drawing starts to match the picture, and it rises again when later edits change the place. The date is at the bottom of the valley.

*Map pictures and data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), saved by the [Internet Archive](https://web.archive.org/), history from [ohsome](https://ohsome.org/copyrights).*

A real map picture also has street names, icons and its own colors, and none of those should decide the date. For each day, the program finds the colors that make the drawing fit best, so it never has to learn a map style. It also limits how much one wrong pixel, or one small square of the picture, can say against a day. A street name looks equally wrong on every day, so it cancels out.

## How well does it work?

I tested it on 100 pictures of places it had not seen. All are real map images of openstreetmap.org that the Internet Archive saved between 2013 and 2026, so I can compare each answer with the day the picture was saved.

| | Pictures | Median error |
|---|---:|---:|
| **All** | 100 | **44 days** |
| Mumbai | 35 | 28 days |
| Los Angeles | 65 | 84 days |

65 of the 100 answers were within 90 days, and 35 were within 30. Always guessing the same date gives a median error of 964 days. A simpler search that looks only at the buildings gives 223 days, so the smaller clues are worth the work.

For 7 of the pictures, the archive had sent me a capture from another day than the one I asked for. I found that after the test and corrected those dates. With the wrong dates, the median was 50 days.

## Where it goes wrong

I do not know the full reason why Los Angeles is harder, but one weakness is easy to see on the coast:

![A map picture of Hermosa Beach, Los Angeles, saved in April 2015. The drawing for that day has the land in the color of the sea. The program answered September 2018.](/img/dating-map-pictures/fails.png)

This picture of Hermosa Beach is from April 2015, and the program said September 2018. OpenStreetMap stores the coast as a line and not as an area of water, so the program has no shape for the sea. It has to work out from the colors which empty ground is water and which is land. Here it painted the beach town blue, and the correct year no longer looked correct.

There are other weak spots:

- **It has to know the place.** You tell it where the picture is, and it tells you when.
- **Quiet places have no clock.** If nobody edits a neighbourhood for a year, every day of that year gives the same picture.
- **Some answers are far off.** 8 of the 100 missed by more than a year.
- **It is too sure of itself.** I built the date range to hold the right day 80% of the time. It held the saved date for 68 of the 100.
- **I tested one kind of map.** All pictures were OpenStreetMap's own, in two cities. I have not tried a photo of a paper map or a map from another company.

The map in a picture can also be a little older than the day the archive saved it. That does not explain every miss, because 37 answers are more than 30 days *after* the saved date.

I like that no one planned this. Volunteers fixed their streets one edit at a time, and together they left a clock behind. When I searched in December 2026, I found no other tool that reads it from a picture. If you know one, please tell me.

You can [play with the time machine](https://yashbitla.com/map-time-machine/) in your browser. The [code and all results](https://github.com/yash-bitla/map-time-machine/tree/main/detective) are on GitHub.
