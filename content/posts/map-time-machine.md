---
title: A time machine for OpenStreetMap
date: 2026-12-30
image: /img/map-time-machine/preview.jpg
image_alt: The map of Venice, Los Angeles, on 1 April 2016 and on 30 November 2026, with a line between the two
summary: Pick a day since 2008 and see Los Angeles or Mumbai as OpenStreetMap showed it. I made my own file format for this, and ordinary map tiles beat it on size.
---

On 1 April 2016, OpenStreetMap had 467 buildings in a two-kilometre square around Venice, Los Angeles. A month later it had 6,178. You can [see it on the map](https://yashbitla.com/map-time-machine/#-118.46900,33.99000,2.00,2016-04-01): move the slider a little to the right.

Nobody built 5,700 houses in April. Volunteers had started to [import the city's building outlines](https://wiki.openstreetmap.org/wiki/Los_Angeles,_California/Buildings_Import), which are public data, and that month they reached Venice.

![Venice, Los Angeles, on one map with a line in the middle. Left, on 1 April 2016, most blocks are empty. Right, on 30 November 2026, buildings fill the blocks.](/img/map-time-machine/venice.jpg)

*Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), history from [ohsome](https://ohsome.org/copyrights).*

OpenStreetMap keeps old versions of what its volunteers draw, so you can ask what the map looked like on any day. I built [a page](https://yashbitla.com/map-time-machine/) that does this for Los Angeles and Mumbai, back to 2008. It shows when people **mapped** a thing, which can be decades after someone built it.

I did not want to run a server with a database, so the page reads plain files on ordinary storage. I designed my own file format for that. If you only want to show old maps, you probably do not need it. Use ordinary map tiles, the small squares that most web maps are made of, and save one set for each period of history. I raced the two, and the tiles were smaller.

## Photos and a diary

There are two obvious ways to store the past.

You can take a **photo**: save the whole map every few months. Reading one is quick, but you store the same unchanged street again and again. Or you can keep a **diary**: save the first map, then write down each change. The file is small, but to see 2014 you must read every change since 2008.

I mixed them. Each part of the city gets its own periods. A period starts with a photo of what stayed the same, followed by a diary of what changed. Say a cafe became a bank in 2015. In the period from 2013 to 2018, the street is stored once, and the cafe and the bank each get a line with their dates. You read that one period and none of the years before it.

![Three ways to store the past. With photos, you read one photo but store many. With a diary, you read all changes from the start. With both, you read one short period.](/img/map-time-machine/layout.svg)

A busy street gets many short periods, and a quiet field gets a few long ones. The browser reads a small index, works out which pieces it needs, and asks for those bytes only. The file for Los Angeles is 1.5 GB, and a typical view downloads 121 KB of it.

## Race the boring rival first

I first compared my format with GeoParquet, a common format for map data. Mine needed 45% of the bytes of the best GeoParquet layout I could make. That looked like a win, but someone who wants this page would probably start with tiles.

So I raced against tiles too, packed into one [PMTiles](https://docs.protomaps.com/pmtiles/) file for each period. Before I built any rival, I wrote down what winning meant: at most two thirds of the bytes of each rival, and a lower load time in Chrome.

I lost on both. The tiles needed about half my bytes and loaded in 231 ms. Mine took 649 ms.

I made the shapes and the index smaller, drew 240 new test views and raced again:

| Typical view | Mumbai | Los Angeles | Load time |
|---|---:|---:|---:|
| My format, second version | 57 KB | 121 KB | **212 ms** |
| Tiles, one set for each period | **47 KB** | **84 KB** | 226 ms |

*Medians. Sizes are for 240 views. Load times are for 48 of them, on my own computer with a simulated 4G connection (60 ms per request, 20 Mbit/s).*

I did not win this one either. In the middle case my format needed 1.11 times the bytes of the tiles, and my rule asked for 0.67. It was faster in 33 of the 48 timed views, but that lead is thin. Both sides had a short list of their contents before the clock started. Without its list, my format takes 284 ms and falls behind.

I had built and tuned a whole format before I tried the option most people would reach for. Next time I will race that one first.

## When my format makes sense

The tiles round each position to about 60 cm. My format returns every shape exactly as OpenStreetMap has it, and I checked all 240 answers against the source data. On a screen you will not see the difference. If you want to measure a building or compare two versions of a road, you might.

The real internet is slower than my simulation. On the live page, a typical view took about 2 seconds from my laptop, because each request took about 0.4 seconds. I did not race the tiles there. The map also leaves out things made of several parts, such as some lakes and large rivers, and on some early dates the sea has no color because the coastline has gaps.

The [code, the rules and all results](https://github.com/yash-bitla/map-time-machine) are on GitHub, and you can [build the map for your own city](https://github.com/yash-bitla/map-time-machine#make-your-own-data) with a free API key. I also ran the machine backwards, to [find the date of a map picture](/blog/dating-map-pictures/).
