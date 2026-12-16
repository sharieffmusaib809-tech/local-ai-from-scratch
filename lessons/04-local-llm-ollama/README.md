# Lesson 4: Running a local LLM with Ollama

## Key ideas
- **Ollama** is the engine: it downloads models, runs them on the GPU and serves an API at `localhost:11434`. It works like Docker (`pull`, `run`, `ps`).
- **Qwen** is the LLM: an open-weight model family by Alibaba Cloud. Ollama is the player, Qwen is the movie.
- **Model size = parameters × bytes per parameter.** Quantization stores weights with fewer bits:

| `qwen3.6:27b` version | Bytes / parameter | Size |
|---|---|---|
| bf16 | 2 | 56 GB |
| q8_0 | 1 | 30 GB |
| q4_K_M | ~0.6 | 17 GB |

- **Mixture of Experts**: `qwen3.6:35b-a3b` has 35B parameters but uses ~3B per token. All of it must fit in memory, but it runs at roughly the speed of a 3B model.
- On Apple Silicon the GPU can use about 75% of RAM by default (≈36 GB of 48 GB).

## Reading a model name: `qwen3.6:35b-a3b-q4_K_M`
| Part | Meaning |
|---|---|
| `qwen3.6` | family and version |
| `35b` | 35B parameters in total |
| `a3b` | ~3B active per token |
| `q4_K_M` | 4-bit quantization |

## Commands
```bash
ollama pull qwen3.5:4b                         # download
ollama run qwen3.5:4b --verbose --think=false   # chat, show speed, no hidden reasoning
ollama ps                                       # models loaded in memory right now
ollama list                                     # models downloaded to disk
ollama show qwen3.5:4b --template               # the chat template
```
Models unload after about 5 idle minutes, so `ollama ps` can be empty.

## Run the API script
```bash
python ollama_chat.py
```

## My results (MacBook Pro M5 Pro, 48 GB)
`ollama ps`:
```
NAME         SIZE    PROCESSOR  CONTEXT  RUNNER
qwen3.5:4b   4.1 GB  100% GPU   32768    mlx
```

Same question, same 2-sentence answer:

| | Tokens generated | Total time | Speed |
|---|---|---|---|
| Thinking on | 1,717 | 24.4 s | 72 tok/s |
| Thinking off | **53** | **0.8 s** | 70 tok/s |

`ollama_chat.py`:
```
--- temperature 0.0 ---
Nexus                          [30 in, 2 out, 38 tok/s]
Nexus                          [30 in, 2 out, 35 tok/s]
Nexus                          [30 in, 2 out, 36 tok/s]

--- temperature 1.5 ---
Botch                          [30 in, 2 out, 39 tok/s]
TalkBot                        [30 in, 2 out, 35 tok/s]
Nexus                          [30 in, 2 out, 37 tok/s]
```

## What I learned
- Speed and cost depend on **how many tokens** are generated. Thinking made the same answer 30× slower.
- Use thinking for hard reasoning; turn it off for chat, RAG and tool calls.
- **The model has no memory**: the whole conversation is resent every turn (prompt grew from 22 to 97 tokens). The KV cache reused 18 already-processed tokens.
- Prompt processing gets faster with longer prompts (25 → 419 tok/s) because fixed overhead matters less.
- Speeds measured on 2-token outputs aren't reliable; overhead dominates.
