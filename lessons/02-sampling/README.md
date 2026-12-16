# Lesson 2: Sampling and temperature

## Key idea
The model's last layer gives a raw score (**logit**) to every token in its vocabulary. Three steps turn those scores into one chosen token:

1. **Softmax**: `p = e^(logit/T) / Σ e^(logit/T)` turns scores into probabilities that add up to 1.
2. **Temperature (T)**: dividing by T sharpens (low T) or flattens (high T) the probabilities.
3. **Filter and sample**: top-k keeps the k best tokens, top-p keeps the smallest set adding up to p; then one token is drawn at random.

| Temperature | Behaviour | Use for |
|---|---|---|
| 0 – 0.3 | Calm: nearly the same answer every time | RAG, code, tool calls |
| 0.7 – 1.0 | Balanced | Normal chat |
| 1.2 + | Adventurous: varied, eventually nonsense | Brainstorming |

## Run
```bash
python sampling.py
```

## My results
At T=0.2, "mat" was picked 20 out of 20 times. At T=2.0, top-p kept 4 tokens and "roof" appeared.

On a real model (Lesson 4), naming a contact-center assistant:
```
temperature 0.0: Nexus, Nexus, Nexus
temperature 1.5: Botch, TalkBot, Nexus
```

## What I learned
- High temperature isn't fully random: the model still picks sensible tokens, just less likely ones. "Botch" (meaning "to mess up") is an unlikely, poor pick.
- **Low temperature means consistent, not correct.** A wrong top answer comes out wrong every time.
- The model must always pick a token, so it has no built-in "I don't know". That's one cause of hallucination.
