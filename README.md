# How fast can a local AI talk shit?

**Jaime Lawson · Phoenix Applied Technologies**  
Local inference on consumer hardware · December 2026

[Voice timing and both jokes](VOICE.md) · [Methods](METHOD.md) · [Reproduce the summaries](#check-the-numbers)

I have a German Shepherd in charge of security, a $70 GTX 1080 Ti, and a wiener joke in my regression suite.

> **Jaime** Bernard, how big are your balls?
>
> **Bernard** Bitch, they're hanging down in my knees.

Yes, **in**. We ran it three times. Apparently that's where he keeps them.

Bernard is my local AI assistant. I taught him that line. In [three warm runs](AFTER-HOURS.md), the first text appeared in 2.084, 2.895 and 2.087 seconds.

Then I turned the speakers on.

> **Jaime** Bernard, how big is your wiener?
>
> **Bernard** It's 10 inches. Just go ask your mom. I'm hung like a donkey.

Admin clocked **1.473 seconds** from Send to the first text. From the last detected speech frame to the audio player starting, the same reply took **3.235 seconds**. That’s the player starting, not when the joke was audible. [Where the rest of the time went](VOICE.md).

Here's why I timed a dick joke. Once Bernard gets rolling at 18–20 tokens a second, he's already faster than I can read. What kills the joke is sitting there wondering if he heard me.

Before that voice session, we timed two changes on my Linux workstation. One raised generation speed by 42.75% in a short Flint Q8 run. The other got an answer on screen sooner in 102 of 103 comparisons. The jokes were separate tests.

## A faster GPU kernel hit the token cap ten seconds sooner

I wanted the GTX 1080 Ti to do real work alongside the RTX 4060. In a Flint Q8 test, we changed how threads on the older GPU read weights. Reading neighboring bytes together and staging them in shared memory kept the arithmetic and model precision intact.

| Short Flint run | Original | Updated |
|---|---:|---:|
| Generation speed | 22.04 tokens/s | 31.45 tokens/s |
| First streamed text | 2.462 s | 2.444 s |
| Time to the 768-token cap | 37.22 s | 26.79 s |

**Generation ran 42.75% faster. The stream started just 18 milliseconds sooner.** That difference in start time is too small to interpret from one pair of runs. The stream included reasoning and reached the cap before a finished answer. A user could still be waiting to read the first sentence.

Both runs used the same cards. The comparison isolates one change to the Pascal implementation. [All three workloads](data/flint.csv) · [Test conditions](METHOD.md#flint-q8--december-5)

The tradeoff showed up on the same short run. We moved about 1.3% more data, and the lowest sampled free memory on the 1080 Ti dropped from 301 to 238 MiB. We kept this version experimental.

## Getting Bernard to answer sooner

We measured the wait from clicking Send until Bernard's application actually displayed an answer. In this separate Gemma experiment the 4060 handled text with CPU assistance. The 1080 Ti was reserved for vision.

The model uses specialized groups of weights called experts. The original engine sometimes moved almost a whole layer of experts into GPU memory before it knew which ones it needed. We used the previous pass as a guide, fetched misses on demand, reused temporary storage and avoided repeating work when saving a prompt checkpoint.

![One point per matched request. The updated build displayed a reply sooner on 102 of 103 requests.](wait.svg)

| Same 103 requests per build | Original | Updated |
|---|---:|---:|
| Median wait | 4.242 s | 3.815 s |
| 90th percentile wait | 10.853 s | 9.013 s |
| Total wait | 558.351 s | 481.440 s |
| Time processing prompts | 383.412 s | 303.566 s |
| Time generating output | 36.182 s | 37.726 s |
| Expert data transferred | 1,999.60 GB | 1,350.81 GB |
| Requests passing all checks | 102 / 103 | 102 / 103 |

The updated build spent **79.85 fewer seconds processing prompts** across the suite, even as generation took 1.54 seconds longer in total. I spent 76.91 fewer seconds waiting for answers.

## The one we lost and the one we got wrong

**Pair 97** was the only one that got slower. The wait went from 4.070 to 4.345 seconds. The reply grew from 12 tokens to 30. Both answers passed.

**Pair 99** got 1.547 seconds faster. Both builds got the answer right and failed the instructions. I asked for just yes or no. Both times Bernard said “No” and kept going.

So I can get this machine to tell me exactly where it keeps its balls three times in a row. Getting it to say one word and shut the hell up is still an open research problem.

## The part that humbled us

We timed our new memory optimization, then checked whether the code had actually run. It hadn’t. The engine reserves one extra position internally. We were off by one, fixed the check and excluded that run from the speedup claim. The final build also took about half a second longer to start. I can live with that for a machine that stays on.

[What we tried, what we dropped and why](METHOD.md#what-we-tried) · [Nine early trials](data/probes.csv)

## Check the numbers

Run `python3 results.py` with Python 3.10 or later. Add `--chart` to regenerate the figure. The script reads the included measurements offline using the standard library. The [synthetic test kit](synthetic/README.md) includes a separate ten-request engine test and saved timing records and token hashes for comparison. Repeating the original desktop experiments would require the corresponding engine builds, models and application test environment.

[Method and limits](METHOD.md) · [103 anonymous pairs](data/bernard.csv) · [Time to punchline](AFTER-HOURS.md)

**Research lead** · Jaime Lawson, Phoenix Applied Technologies. I set the hardware constraints, chose the performance questions and directed the experiments. Codex assisted with implementation, tests, analysis and writing.

Earlier public work includes [Phoenix Hybrid Inference](https://github.com/drgf2y7cb7-afk/phoenix-hybrid-inference) and the [Flint Q8 benchmark](https://github.com/drgf2y7cb7-afk/phoenix-flint-q8-benchmark). Those repositories document separate experiments.

## License

The benchmark scripts (`results.py`, `synthetic/compare.py`, and `synthetic/measure.py`) are licensed under [Apache-2.0](licenses/Apache-2.0.txt). That license does not cover the articles, quoted dialogue, measurement data, saved results, or chart. Those materials are not offered under an open license.
