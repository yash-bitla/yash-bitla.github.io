---
title: 5,700 buildings appeared on the map of Venice Beach in one month. I built a time machine to watch it happen.
date: 2026-12-30
image: /img/map-time-machine/preview.jpg
image_alt: The map of Venice, Los Angeles, on 1 April 2016 and on 30 November 2026, with a line between the two
summary: OpenStreetMap remembers its own past. I put almost 19 years of Los Angeles and Mumbai behind a date slider, with no database, and raced my file format against the usual tools.
---

On 1 April 2016, OpenStreetMap had 467 buildings in a two-kilometre square around Venice, Los Angeles. A month later it had 6,178. You can [see it on the map](https://yashbitla.com/map-time-machine/#-118.46900,33.99000,2.00,2016-04-01): move the slider a little to the right.

Nobody built 5,700 houses in April. Volunteers had started to [import the city's building outlines](https://wiki.openstreetmap.org/wiki/Los_Angeles,_California/Buildings_Import), which are public data, and that month they reached Venice.

![Venice, Los Angeles, on one map with a line in the middle. Left, on 1 April 2016, most blocks are empty. Right, on 30 November 2026, buildings fill the blocks.](/img/map-time-machine/venice.jpg)

I like this kind of history. OpenStreetMap keeps old versions of what its volunteers draw, so you can ask what the map looked like on any day. I built [a page](https://yashbitla.com/map-time-machine/) that does this for Los Angeles and Mumbai: pick a place, drag a slider, and the map goes back to 2008. It shows when people **mapped** a thing, which can be decades after someone built it.

![Hollywood, Los Angeles, on one map with a line in the middle. Left, on 1 June 2016, the map shows streets and some large buildings. Right, on 30 November 2026, buildings line the streets.](/img/map-time-machine/hollywood.jpg)

*Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), history from [ohsome](https://ohsome.org/copyrights).*

The usual way to build this is a database on a server that answers each request. I did not want to run a server, so I set a harder rule: only plain files on ordinary storage. The browser has to find the right few kilobytes in a file of up to 1.5 GB by itself.

## Photos and a diary

There are two obvious ways to store the past.

You can take a **photo**: save the whole map every few months. Reading one is quick, but you store the same unchanged street again and again. Or you can keep a **diary**: save the first map, then write down each change. The file is small, but to see 2014 you must read every change since 2008.

I mixed them. Each part of the city gets its own periods. A period starts with a photo of what stayed the same, followed by a diary of what changed. Say a cafe became a bank in 2015. In the period from 2013 to 2018, the street is stored once, and the cafe and the bank each get a line with their dates. You read that one period and none of the years before it.

![Three ways to store the past. With photos, you read one photo but store many. With a diary, you read all changes from the start. With both, you read one short period.](/img/map-time-machine/layout.svg)

A busy street gets many short periods, and a quiet field gets a few long ones.

The browser reads a small index at the start of the file, works out which pieces it needs, and asks the server for those bytes only. Web servers have supported this for years. It is how a video player jumps to the middle of a film.

## A good result against the wrong rival

I first compared my format with GeoParquet, a common format for map data. Over 240 places and dates in the two cities, mine needed 45% of the bytes of the best GeoParquet layout I could make. I counted the bytes a perfect GeoParquet reader would need, so that was the kind version for the rival.

I could have stopped there and written a happier post. But someone who wants this page would probably not start with GeoParquet. They would take ordinary map tiles, the small squares that most web maps are made of, and save one set for each period of history. So I raced against that too, using [PMTiles](https://docs.protomaps.com/pmtiles/), which packs a set of tiles into one file. That gave 60 files for Mumbai and 45 for Los Angeles.

Before I built any rival, I wrote down what winning meant: at most two thirds of the bytes of each rival, and a lower load time in Chrome.

I lost. The tiles needed about half my bytes and loaded in 231 ms. Mine took 649 ms.

## The second try

Two changes helped most.

**Smaller shapes.** OpenStreetMap stores positions as whole numbers, in steps of about one centimetre. The corners of a house are close together, so I stopped saving each corner in full and saved the step from the corner before it.

**A simpler index.** The first version described the area of each piece again for every period. In the second, each place has fixed cells and one list of periods.

The new format needed 0.57 times the bytes of the old one. I had used up my test places by then, so I drew 240 new ones and raced again.

| Typical view | Mumbai | Los Angeles | Load time |
|---|---:|---:|---:|
| **My format, second version** | 57 KB | 121 KB | **212 ms** |
| Tiles, one set for each period | **47 KB** | **84 KB** | 226 ms |
| Tiles, all history in one set | 245 KB | 415 KB | 489 ms |
| My format, first version | 97 KB | 185 KB | 731 ms |
| DuckDB in the browser, on GeoParquet | 1,897 KB | 5,449 KB | 2,998 ms |

*Medians. Bytes are for 240 views, and for 48 of them with DuckDB. Load times are for 48 views in Chrome, on a simulated 4G connection (60 ms per request, 20 Mbit/s). The time to load the DuckDB program itself is not included.*

I did not win this one either. Against the tiles, my format was faster in 33 of 48 views, but it needed more bytes. I divided my bytes by theirs for each of the 240 views, and the middle value was 1.11. My own rule asked for 0.67.

## What the extra bytes buy

The tiles round each position to about 60 cm. My format returns every shape exactly as OpenStreetMap has it, and I checked all 240 answers against the source data. For a picture on a screen you will not see the difference. If you want to measure a building or compare two versions of a road, you might.

So here is what I would tell someone with the same problem:

- **To show old maps, use tiles, with one set for each period.** You get existing tools and the smallest download I measured.
- **To get the exact data back, a format like mine makes sense.** It costs more to download: 57 KB against 47 in Mumbai, and 121 against 84 in Los Angeles.
- **For a page that must open fast, avoid a database in the browser.** DuckDB is a great tool for questions I cannot predict. This page always asks the same one.

Next time I will race the boring rival first. I built and tuned a whole format before I tried the option most people would reach for.

## How far to trust this

I tested two cities, on my own computer, with a simulated network. The real internet is slower. On the [live page](https://yashbitla.com/map-time-machine/), a typical view took about 2 seconds from my laptop, because each request took about 0.4 seconds and not the 0.06 of my simulation. I did not race the other formats there. In the second race, my new format and the period tiles both had a short list of their contents before the clock started. The bytes of those lists count, but the trip to fetch them does not. Without its list, my format takes 284 ms and falls behind the tiles.

The map leaves out things made of several parts, such as some lakes and large rivers. On some early dates the coastline has gaps, and there the page leaves the sea without color.

I used AI agents to write the code and run the tests. I set each pass mark before its result existed, and the misses are in the repository next to the wins.

The [code, the rules and all results](https://github.com/yash-bitla/map-time-machine) are on GitHub. You can also [build the map for your own city](https://github.com/yash-bitla/map-time-machine#make-your-own-data) with a free API key.
