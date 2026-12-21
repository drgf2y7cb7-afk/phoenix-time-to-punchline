# Time to punchline, with the speakers on

**Jaime Lawson · Phoenix Applied Technologies · December 20, 2026**

I was watching the timer when Bernard added a line to an old joke.

> **Jaime** Bernard, how big is your wiener?
>
> **Bernard** It's 10 inches. Just go ask your mom. I'm hung like a donkey.

First text appeared in **1.47 seconds** from Send. That isn’t how long it took to hear the joke.

## Four timing measurements for the same joke

| What I measured on that turn | Seconds |
|---|---:|
| From the last detected speech to Send | 1.457 |
| From Send to the first text in Admin | 1.473 |
| From Send to the audio player starting | 1.779 |
| From the last detected speech to the audio player starting | **3.235** |

I had the pause set to one second so I could collect my thoughts. The speech recognizer took another 422 milliseconds. By the time Admin started its timer, I’d already spent almost a second and a half waiting. The first audio clip covered the opening two sentences. The donkey line came in the second clip.

## Four trips to the principal’s office

| Sample | Prompt tokens reused / total | Generated tokens | Send to text | Send to player | End of speech to player | Voice cache |
|:--|--:|--:|--:|--:|--:|:--|
| A · Earlier wiener joke | 22,528 / 30,011 | 15 | 5.472 s | 5.777 s | 7.223 s | Miss |
| B · Knees, first try | 0 / 4,004 | 13 | 2.073 s | 2.333 s | 3.794 s | Miss |
| C · Knees, repeat | 2,948 / 3,962 | 13 | **1.270 s** | **1.285 s** | **2.744 s** | Hit |
| D · Donkey | 2,948 / 4,254 | 23 | 1.473 s | 1.779 s | 3.235 s | Two misses |

On A, I asked “Do you remember how big your wiener is?” Bernard stopped at “Just go ask your mom.” By D, he’d found another ten tokens’ worth of self-confidence.

On B and C, I got exactly the same answer.

> **Jaime** Hey Bernard, how big are your balls?
>
> **Bernard** Bitch, they're hanging down in my knees.

I dropped “Hey” on the repeat. Gemma spent 827 ms processing the prompt, down from 1,603 ms. It still generated all 13 output tokens. The voice service could reuse the entire audio clip. Preparing it took 2.6 ms on C versus 255.1 ms on B.

D reused the same number of prompt tokens as C. Both of D’s audio clips needed fresh synthesis. So when someone asks whether the answer was cached, I have to ask which part they mean.

## I almost gave the weather report credit for the joke

The fastest response in the earlier 27-turn conversation reached the player in 2.086 seconds from the last detected speech. It felt like the right number for the joke. We matched the timing record to the message. It was the weather forecast.

That conversation included A. B, C and D came later. Across the 27 turns in two chats, median speech recognition took **0.471 s**, median Send to text was **5.792 s**, and median end of speech to player was **7.611 s**. The conversation felt responsive to me because I could cut in. The log shows one reply stopped during playback, followed by my next request in the same chat.

We also fed a simulated speaker back into a virtual microphone. When both voices kept talking through the whole sentence, the recognizer lost “add twelve” in both trials. When we stopped the first voice on detection, it kept the correction to nine and the instruction to add twelve in three of three trials. The first word still went missing. That’s why I want Bernard to yield when I interrupt.

## Check the numbers

Run `python3 -B results.py` from the project root. It reads [four selected turns](data/punchlines.csv) and [27 de-identified timing rows](data/voice-session.csv) offline. The latter are sorted by response time. The public data exclude the conversation history, recordings, machine paths, IDs and timestamps. Only the selected jokes are quoted here.

We used a Ryzen 9 5900X, an RTX 4060 for Gemma, a GTX 1080 Ti for the desktop and vision, local Whisper recognition and Piper speech synthesis. The [December 17 text checks](AFTER-HOURS.md) and the [103-pair build comparison](README.md#getting-bernard-to-answer-sooner) used the earlier platform. This is a different workload.

These are selected observations with different histories and wording. Both caches and the wording changed across these turns. The last speech marker is the arrival of the last voice frame detected by the application. Send starts the model request. Visible text uses Admin’s first visible response event. Player launch is a software event. Speaker buffering, the first audible syllable, and the timing of the last word remain unmeasured. Independent rounding can shift sums by a millisecond. Each median comes from its own column.
