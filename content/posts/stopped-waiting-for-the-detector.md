---
title: I stopped waiting for my object detector
date: 2026-10-09
summary: My person detector was too slow for live video, so I ran it in the background. That helped only after I corrected its late boxes, and making the model faster helped more.
---

My person detector takes about 80 ms a frame on my laptop CPU. A camera at 30 frames a second sends a new frame every 33 ms. If the program waits for the detector, its boxes show where people were, about 100 ms ago. Running the detector in the background fixed that, but only after I moved its late boxes to where people are now. Then a faster version of the same model, in a plain loop that waits, beat the whole background design.

![Two views of the same street. On the left the boxes trail behind the people. On the right they stay on them.](/img/leantrack-demo.gif)

On the left, the program waits. On the right, the detector runs in the background. Same detector, same video. The footage is from [MOT17](https://motchallenge.net/data/MOT17/), a public set of street videos with every person labelled.

I built [leantrack](https://github.com/yash-bitla/leantrack) to measure this. It follows each person through a video and tries to keep the same ID on them. I scored it on the seven MOT17 training videos with HOTA, a score from 0 to 100 that rewards both finding people and keeping their IDs.

The camera here is simulated. Frames arrive on a simulated clock, using detector times I measured on an Apple M3 Pro CPU. An output counts for a frame only if it is ready before the next one arrives.

| Detector | How it runs | HOTA |
|---|---|---:|
| YOLOX-s | Program waits | 32.9 |
| YOLOX-s | Background, late boxes corrected | 34.5 |
| YOLOX-s | Background, late boxes used as they are | 31.6 |
| YOLOX-m (larger) | Background, late boxes corrected | 33.0 |
| YOLOX-s, 8-bit | Program waits | 36.4 |

Each row is one run on one laptop. Changing only the detector's timing moves HOTA by about 0.7, so I treat smaller gaps between these rows as noise. The detector has general-purpose weights and was never trained on MOT17, so read the scores against each other and not against published ones.

## A late box needs correcting

In the background design, every frame gets an answer without waiting. Between detector results, the tracker moves the boxes with optical flow, which follows small patches of the image from one frame to the next. The mean delay drops from 101.4 ms to 5.1 ms.

The detector's own results still arrive about three frames late. If I use those boxes as they are, the score is 31.6, below the 32.9 I get by waiting. If I first use optical flow to move them forward to the current frame, it is 34.5.

That comparison is for YOLOX-s. With the slower YOLOX-m, even uncorrected boxes beat waiting, 28.6 to 26.8, but correcting them still added 4.4 points.

## The bigger model lost

When time does not count, the larger YOLOX-m beats YOLOX-s, 40.0 to 37.5. On the simulated live stream, with both in the background, it loses, 33.0 to 34.5. Its results are about five frames old when they arrive, against about three for YOLOX-s. The extra accuracy did not make up for the extra delay.

Smaller is not always better, though. YOLOX-tiny is fast enough to keep up with the camera, and it scored 31.9.

## A faster model beat the scheduling

Quantization stores a model's numbers with less precision so that it runs faster. I converted YOLOX-s to 8-bit integers. It became 2.8 times faster, about 28 ms a frame, and lost 1.0 point when time does not count.

On average it now fits between two camera frames. In a plain loop that waits, it scored 36.4, which is 1.9 points above my background design with the original model. The speedup depends on the processor, and I tried only this one.

So if I started again, I would try to make the detector faster first. If it still could not keep up with the camera, I would move it to the background and correct its late boxes.

The idea of scoring a result against the moment it arrives comes from [Towards Streaming Perception](https://arxiv.org/abs/2005.10420), and my results agree with that work. The code, the full tables and the other experiments, including the ones that failed, are in the [repository](https://github.com/yash-bitla/leantrack).
