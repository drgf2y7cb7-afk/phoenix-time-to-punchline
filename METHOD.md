# Measurement notes

For the December 5 and 16 tests, the workstation used a Ryzen 7 3700X, an RTX 4060 8 GB and a GTX 1080 Ti 11 GB. The two experiments use different models and different definitions of first response. Each comparison is valid only within its own setup. Both exclude engine startup, speech synthesis, sound playback and avatar animation.

## Flint Q8 · December 5

The control and updated builds used the same Q8 weights, equal expert ownership across the two GPUs, eight CPU workers split evenly, an 8,192-token context, FP16 KV, a single active request, no speculation and no prompt reuse. The 4060 processed wide prompts. Only the CUDA implementation for the 1080 Ti changed.

[Flint data](data/flint.csv) contains one timed pass per build and workload. The short test followed a warm-up. The two chat rows measure the start of streamed output, including any reasoning. The raw-token test has no first-stream measurement and leaves that column blank. The tests ended at fixed token counts. Output checks matched within each pair. The raw-token test compared token IDs. These probes measure timing. Answer quality requires a separate test. The percentages use the original rates before rounding.

## Bernard and Gemma · December 16

Gemma 4 26B A4B UD-IQ4_XS ran under NInfer with eight CPU expert workers, 65,536 context, INT8 KV, one slot, 1,280 MiB of expert cache and 4,096 MiB of host prefix cache. The RTX 4060 used PCIe 3.0 ×8. The idle vision helper stayed on the 1080 Ti. We compared two software builds on the same computer.

[Paired observations](data/bernard.csv) cover 30 ordinary requests, 28 follow-ups, 32 tool requests and 13 source checks. The application ran in isolated test profiles with synthetic data. The builds ran sequentially. Three workload groups used two orders with the build order reversed. The source checks used one order. The 103 pairs include repeated scenarios and represent 123 model calls per build. The same workload can appear several times.

- **Seconds** run from Send to the first verified answer displayed. The displayed answer can follow several calls and tool checks.
- **Prefill and decode** sum prompt and generation seconds across calls. Remaining time includes the app, memory, checks, tools and display.
- **Expert GB** is the difference in the engine's cumulative transferred-byte counter divided by one billion. It excludes KV transfers. It measures traffic over time.
- **Grade** records whether the request passed every check. Both builds added unwanted explanation to the same yes-or-no reply. Live sampling allowed different output lengths. The slower reply and the formatting miss were different requests.
- **P90** uses the nearest rank, the 93rd value after sorting 103 waits. The 13.77% reduction in total wait uses the sums of paired times. The median and P90 describe these observations on one machine.

The CSV omits messages, local paths, machine identifiers and tool payloads. The historical builds and private test environments are outside this release. The top-level `results.py` recomputes the summaries from measured rows. It never contacts the inference engine.

## What we tried

### Flint · How much time was the 4060 spending waiting?

In a three-second trace, the primary GPU spent 1.423 seconds in kernels waiting for data. About 0.595 seconds overlapped computation on the 1080 Ti. Those periods overlap, so adding them would double-count time. The profiler failed to collect memory-efficiency counters. We can't say how much of the wait was due to bandwidth.

We changed the 1080 Ti kernel so neighboring threads read adjacent Q8 weights into shared memory. The math and reduction order stayed the same. All 48 full-model comparisons and 96 replays matched exactly. The short run moved 55.934 → 56.666 GB. The lowest free VRAM sample went from 301 → 238 MiB on the short run and 125 → 309 MiB on the long runs. Desktop use varied. These are historical observations on one machine, with no consistent memory saving.

### Bernard · Can we avoid moving weights twice?

| Trial | What we saw | Decision |
|---|---|---|
| Different CUDA copy kernel | Total wait rose from 54.028 to 55.405 s in the early probe. | Dropped it. |
| Smaller prompt chunks | More free GPU memory, but 59.095 s of waiting. | Kept 2,048-token chunks. |
| First attempt at workspace reuse | The check expected 65,536 positions. The engine reserves 65,537 including the start token, so reuse never ran. | Excluded the timing from reuse claims and fixed the check. |
| Selective transfers, buffer reuse and shared checkpoints | On 12 fixed requests, prompt time fell from 36.093 to 29.274 s with matching outputs. | Kept the combination. Its overall gain can't be assigned to one change. |
| Larger cache | On the same clean build, requesting 1,504 instead of 1,280 MiB saved 0.428 s of prompt time across 12 requests. Minimum sampled free memory fell from 630 to 511 MiB. | Kept 1,280 MiB for headroom. |

The engine predicts transfers from the previous pass through each layer. The router still chooses the experts. Any missing weights load on demand. We reused temporary buffers after their last reader and saved the shared prompt state while the weights were available. Two diagnostic restores matched byte for byte.

Median startup rose from 11.494 to 11.984 s across seven starts per build. After a client disconnected during a fresh prompt, release took 1.644 → 2.010 s. With a shared prefix it took 1.098 → 1.036 s. Each interruption was tried once per build. None generated output. All six follow-ups matched.

[Exploratory trials](data/probes.csv) · [Fixed replay at temperature zero and seed 41](data/fixed.csv) · [Startup](data/startup.csv) · [Disconnects](data/disconnect.csv)

In the trial files, times are seconds, GB counts traffic, and MiB measures memory. The exploratory runs, fixed replays, synthetic inputs and 103 desktop pairs answer different questions. Their totals must stay separate.

## Voice session · December 20

[Voice timing and measurement limits](VOICE.md#check-the-numbers) cover the later 5900X system. The two voice CSVs give durations in milliseconds. Only the first audio clip is timed in the preparation column. The cache column records a hit or miss for each synthesized clip, in playback order.
