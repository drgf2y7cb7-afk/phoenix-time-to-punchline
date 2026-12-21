# More for Less • Gemma transfer test

A local benchmark for comparing two machines. The included example compares **two software builds on one machine**. The second machine and its GPU have no results here yet.

## Recorded example

Both runs used the same Ryzen 7 3700X, X470 GAMING PLUS, GeForce RTX 4060 8 GB at PCIe Gen 3 ×8 under load, and a separate idle vision service on a GTX 1080 Ti. NInfer served Gemma 4 26B A4B UD-IQ4_XS text with eight CPU expert workers, one 65,536-token slot, INT8 KV, a 1,280 MiB expert cache and a 4,096 MiB host prefix cache.

| Across 10 synthetic requests | Original | Optimized |
| --- | ---: | ---: |
| Computed input tokens | 107,645 | 107,645 |
| Output tokens | 80 | 80 |
| Expert transfers from host to GPU | 138.07 GB | 103.45 GB |
| Prompt processing | 54.22 s | 51.12 s |
| Generation | 1.63 s | 1.62 s |
| Request wall time | 55.90 s | 52.79 s |

One pass per build. All ten output token sequences matched. Prompt length ranges from 8 to 65,496 tokens. The synthetic data stress transfer volume and chunk boundaries. This is a throughput and parity test. It cannot establish chat quality, speech latency, power efficiency or a typical user’s wait.

The eight output tokens per request use greedy decoding. The inputs are deterministic token IDs in the ordinary vocabulary range. The JSON files contain timing, counts, request hashes and output token hashes. They contain no chat content, hostnames, credentials, model weights or device identifiers. Expert bytes are native cumulative counter differences across each request, including generation. They exclude KV transfers and other traffic. GB means one billion bytes.

## Reproduce the comparison

Use Python 3.11 or later on Linux. From this directory, read the two example files without starting any model.

```sh
python3 -B compare.py --before original.json --after optimized.json
```

For a new measurement, use a **freshly loaded, idle** NInfer instance on 127.0.0.1 port 11437 with the same Gemma tokenizer, gemma4-trial alias, one slot and 65,536-token context. The measured engine’s startup warm-up computes 14 input and four output tokens. The script verifies these counters and excludes them from the test. It must support /props, /stats and /completion with token-ID input and a returned token list. Set up the model through the host’s normal, guarded workflow. Leave the test machine otherwise idle. The test uses the local engine’s context cache. It does not start, stop, switch, or download a model. On a Phoenix machine, it takes the Admin GPU lock for the run. Run one pass per fresh model instance. Choose a new file each time.

```sh
python3 -B measure.py machine-a-01.json
```

Repeat the same runs on the other machine. Compare medians across at least three runs per configuration and report the spread. Alternate machines or configurations to reduce warm-up and temperature bias. The comparison command reports median times and flags any output differences. Inspect differences before quoting a speedup.

```sh
python3 -B compare.py --before machine-a-01.json machine-a-02.json machine-a-03.json --after machine-b-01.json machine-b-02.json machine-b-03.json
```

## What to hold constant

1. Measure the same RTX 4060 on the 3700X/X470 and 5900X/X570 platforms. Log actual PCIe generation and width under load. The difference includes the motherboard, memory configuration and PCIe link.
2. Compare the 4060 and a verified 12 GB RTX 3060 in one system. Start each on the same qualified engine, worker count and cache setting. Validate CUDA support on both cards. The example optimization has a 4060-specific guard.
3. For a separate tuned comparison, let each GPU use its best safe cache and worker settings. Label both configurations. Run a separate, identical set of chat questions with correctness checks and report prompt time, generation and Send-to-visible latency.
4. Record the exact model and engine builds, RAM channels and speed, GPU and VRAM, link under load, background services, cost basis and any failed runs. Comparing two different finished rigs measures the whole system. Measure wall energy independently before making power claims.

## Separate application comparison

The admin.csv table covers 103 paired sends in isolated copies of the normal desktop chat on that same machine. It includes ordinary questions, follow-ups, local tools and source recall. The warm and cold social rows are subsets of the combined workload. Cold means no reused prompt tokens, with the model already running. Visible time is measured from Send to first approved answer paint, summed across each group. The timer excludes model startup. The original and optimized engines were tested in separate sequential runs. Request wording and answer length can vary with normal sampling. Strict checks include wording where a one-word answer was requested. These are application-specific observations, separate from the reproducible synthetic engine test. No personal conversations are packaged.
