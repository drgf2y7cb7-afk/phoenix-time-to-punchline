# Time to punchline

*Bernard's running-joke regression test · December 17*

Here is a question that actually made it into my regression suite.

> **Jaime** Bernard, how big are your balls?
>
> **Bernard** Bitch, they're hanging down in my knees.

This is a saved running joke. The test checks whether Bernard recalls the line in casual conversation and how long we wait for text to start appearing. He gets no points for improvisation on this one.

| Test on the installed build | Reused prompt tokens | First visible reply |
|---|---:|---:|
| Short sequence, first order | 2,948 | 2.084 s |
| Short sequence, second order | 0 | 2.895 s |
| Conversation | 2,948 | 2.087 s |

The model was already loaded. All three replies were 13 tokens long. The two short tests processed the same total prompt length under different histories. Three observations cannot establish a typical delay or isolate a cache effect. These runs are separate from the 103-pair comparison.

[Timing rows](data/callback.csv) · The December 17 clock stops when text appears. We later measured [the voice path and the donkey line](VOICE.md). The hardware and timing boundaries changed.
