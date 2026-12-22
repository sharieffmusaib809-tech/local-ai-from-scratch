# AI cheatsheet

Quick, plain answers for when someone asks "so what is all this AI stuff?", plus the deeper follow-ups. Everything here comes from what I built and measured in this repo.

## The basics in one line each

| Term | Plain answer |
|---|---|
| **LLM** | A model that predicts the next token, over and over, in a loop. Chat is just that loop with a conversation as input. |
| **Token** | A piece of text the model reads, about ¾ of an English word. Cost, speed and context size are all counted in tokens. |
| **Temperature** | How adventurous the model is when picking the next token. Low = consistent, high = varied. |
| **Attention** | How each word takes meaning from earlier words, so "bank" in "river bank" differs from "money bank". |
| **Embedding / vector** | A list of numbers (768 for my model) describing what a text means. Similar meanings get similar numbers. |
| **Cosine similarity** | One number from −1 to 1 saying how close two vectors are in meaning. |
| **Vector database** | Stores embeddings on disk and finds the closest ones fast (Chroma, pgvector, Qdrant, Pinecone). |
| **RAG** | Find the relevant documents, put them in the prompt, let the LLM answer from them. |
| **Ollama vs Qwen** | Ollama is the engine that runs models; Qwen is the model. Like a JVM running a JAR. |
| **Quantization** | Storing weights with fewer bits so a model fits in memory: 27B model is 56 GB at full precision, 17 GB at 4-bit. |
| **Chunk** | A small piece of a document (about a paragraph). Documents are cut into chunks once, before any questions. |
| **Top-k** | How many of the best-matching chunks are sent to the LLM for each question. |
| **Threshold** | The minimum similarity score needed to answer at all. Below it, the system says "I don't know". |
| **Eval** | A test suite for an AI system: fixed questions with expected outcomes, scored automatically. |
| **Tool calling** | The model writes a request like "call calculate('1234 * 5678')"; your code runs the function and gives back the result. |
| **Agent** | An LLM that works through a task on its own in a loop: decide the next step, call a tool, read the result, repeat until done. |
| **Human in the loop** | The agent must ask a person before doing anything that changes something, like saving a file. |
| **MCP** | Model Context Protocol: a standard for how AI apps discover and call tools. Put tools in an MCP server once, and any MCP app can use them. |
| **MCP server** | Ordinary code that offers tools through MCP. No LLM and no GPU inside. |
| **Host / client** | The host is the AI app with the LLM; its client is the part that connects to an MCP server. |

## What is a vector in AI?
**Short:** "A vector is a list of numbers that represents something, like a word, sentence or image, as a point in a high-dimensional space. Embedding models are trained so similar meanings end up close together, which lets us compare meaning mathematically."

**Longer:** "For example, nomic-embed-text turns a sentence into 768 numbers. 'How do I transfer a call?' and 'Send a caller to another queue' use different words but point in almost the same direction. We measure that with cosine similarity. This powers semantic search and RAG: embed documents once into a vector database, embed the question, find the nearest documents and pass them to the LLM as context."

| Follow-up | Answer |
|---|---|
| What's an embedding? | The vector an embedding model produces for a piece of text. |
| Why cosine and not distance? | Cosine measures direction (meaning) and ignores length. |
| What's a vector database? | Stores embeddings and finds the nearest ones fast with approximate nearest-neighbour indexes (Chroma, pgvector, Qdrant, Pinecone). |
| Do LLMs use vectors internally? | Yes: tokens become vectors, attention mixes them, the output is a vector of scores over the vocabulary. |
| What are the dimensions? | Learned features, not hand-designed, so individual dimensions aren't human-readable. |
| Who decides the numbers? | The embedding model, which learned how during training. Nobody types them. |

## What is RAG and how do you show it?
"RAG is a pattern, not a single file: documents, an embedding model, a vector store, an LLM and orchestration code. I'd demo it live, show the architecture, explain the design decisions, then the code."

## My RAG, in one answer
"I built a RAG system on a local model with Ollama: nomic-embed-text for retrieval and Qwen for generation. I pass the top 3 chunks because retrieval alone ranked the wrong document first and the LLM corrected it. A similarity threshold refuses out-of-scope questions without calling the LLM. I also found that a high similarity score doesn't guarantee the answer is in the chunk, so the system prompt tells the model to admit when the context doesn't contain the answer. Then I moved it onto real documents: files and PDFs are chunked by paragraph, embedded into Chroma once, and answers cite the source file for each claim. Finally I added a web chat page and an eval set of 14 questions; it scores 14/14, and I used it to pick a threshold of 0.6."

## Why chunk documents?
"An embedding is always a fixed length, 768 numbers for my model, so a whole document squeezed into one vector gets blurry. Paragraph-sized chunks keep the meaning sharp and keep prompts short, because only the matching chunks go to the LLM. Too small is bad too, because a chunk cut mid-explanation loses context. In my test, paragraph chunks raised the top score from 0.77 to 0.85 compared with single sentences."

## Why a vector database instead of a list in memory?
"Persistence, speed and metadata. Vectors are saved to disk so documents aren't re-embedded on every run, an HNSW index finds nearest neighbours without comparing against every vector, and each chunk keeps metadata like its source file, which is what lets answers cite sources. I used Chroma; it stores text and metadata in SQLite plus a separate vector index."

## What can go wrong with RAG?
| Problem I saw | Fix |
|---|---|
| Right document ranked second | Pass the top 3–5, let the LLM choose; add a reranker |
| Out-of-scope question still returns results | Similarity threshold chosen by testing (0.6 for my setup) |
| High score but the answer isn't in the chunk | System prompt tells the model to say it doesn't know |
| All top results from one document | Higher top-k or diversity search (MMR) |
| Documents contradict each other | Fix the documents; RAG repeats what it's given |
| Answer correct but incomplete | Prompt wording and chunk boundaries control completeness |
| Agent retries an action the user refused | Enforce refusals in code, not just in the prompt |
| Same agent task gives different answers | Test agents with evals; never trust a single run |

## What is an eval?
"An eval is a test suite for an AI system, like unit tests for normal code. AI output varies and can be partly right, so instead of one exact check you run a fixed set of realistic questions with known outcomes and score the results. Mine has 14 questions: 11 the documents can answer, with the expected source file and key facts, and 3 that should be refused. Every time I change a setting, model or prompt, I rerun it and compare, so I know whether the change helped."

## Why threshold 0.6? Who decided it?
"I did, based on testing. The embedding model produces the scores, but nobody gives you a cutoff. Every model has its own range; with mine, unrelated text still scores about 0.45. My eval showed irrelevant questions scoring up to 0.53 and relevant ones at least 0.62, so I set the threshold in that gap at 0.6. It blocks out-of-scope questions before they reach the LLM. If I change the documents or the embedding model, I rerun the eval and adjust." (The 768 dimensions have nothing to do with it; that's only the vector length.)

## Why top-k 3? Who decided it?
"Also me. Top-k is how many chunks go to the LLM, a trade-off between finding the answer and keeping the prompt small. 3–5 is a common starting point. My eval found the right file 11 out of 11 times with both 3 and 5, and 3 was faster (0.6 s vs 1.0 s per question), so I kept 3."

## Does top-k split my documents?
"No. Documents are split into chunks once, when they're loaded, controlled by chunk size (600 characters gave me 9 chunks). The question is never split; it becomes one vector, every stored chunk gets a score, and top-k only picks how many of the best ones to send."

## Who decides what?
| Setting | Who decides | How |
|---|---|---|
| Vector size (768) | The embedding model's designers | Fixed by the model |
| Similarity scores | The embedding model | Calculated automatically |
| Threshold | Me | Picked from the gap my eval shows |
| Top-k | Me | Started at 3–5, confirmed with my eval |
| Chunk size | Me | Tested by re-running ingest and the eval |
| Eval questions | Me | Realistic questions with known answers |

## Temperature
"Temperature controls how adventurous the model is when picking the next token. I use 0–0.3 for RAG, code and tool calls so answers are consistent and grounded; higher for brainstorming. Low temperature means consistent, not correct."

## Why are "thinking" models slower?
"They generate hidden reasoning tokens before the answer. In my test the same two-sentence answer took 1,717 tokens and 24 seconds with thinking on, and 53 tokens and 0.8 seconds with it off, at the same ~70 tokens per second. Speed and cost follow the number of tokens."

## What is an agent, and who tells it when to plan?
"An agent is an LLM in a loop with tools and a goal: at each step it decides what to do next, my code runs the tool, the result goes back, and it repeats until it decides it's done. Three things drive it: the model's training gives it the general skill of using tools, my system prompt gives it the rules, like 'check the handbook before escalating', and the task plus the tool results decide each specific step. Nobody hard-codes the order. My ticket agent chose 'list tickets, read rules, fetch each ticket, answer' by itself."

## What went wrong with my agent, and how did you fix it?
"Two things. The same task gave a different, wrong answer on a second run, after only the time in the input changed, so I don't trust single runs and test agents with evals. And when I refused its request to save a report, it kept retrying and apologising. The prompt wasn't enough, so I enforced it in code: a refused action is remembered, and if the agent tries it again the run stops. Anything that must always or never happen belongs in code; the prompt is for guidance."

## Does the model run the tools itself?
"No. An LLM can only write text. With tool calling it writes a request in a trained format, like 'call calculate with 1234 * 5678'. My code reads that request, runs the real function, and sends the result back as text so the model can write the final answer. The functions live in my app, not in the model. That's also why it's safe: nothing happens unless my code chooses to run it."

## What is MCP?
"MCP, the Model Context Protocol, is an open standard for connecting AI apps to tools, like USB-C for AI. You put tools in an MCP server once, and any app that speaks MCP can ask what tools exist (`tools/list`) and run them (`tools/call`) with standard JSON messages. I built one by hand in about 50 lines and again with the official Python SDK, and the official client worked with both."

## Is MCP code, AI or GPUs?
"Neither AI nor GPUs. MCP itself is a protocol, a rulebook for messages, like HTTP. An MCP server is ordinary code: mine used about 78 MB of memory, 0% CPU while waiting, and no GPU. The only GPU in the picture runs the LLM, and any tool that uses AI itself, like my embedding search."

## Where does MCP sit? Does the LLM talk to MCP?
"No. The host app is the bridge. It speaks MCP to the server and the model's API to the LLM. At startup it asks the server for its tools and passes those descriptions to the model. When the model writes a tool request, the host turns it into an MCP tools/call, gets the result and gives it back to the model. The model never knows MCP exists."

## How is MCP different from normal tool calling?
"The same functions do the work. The difference is where they live and how they're reached. With built-in tools, they're imported into one app and only that app can use them. With MCP they live in a separate server with a standard interface, so any MCP app in any language can discover and use them, locally or over the network. It's like moving a function behind a REST API, but with a format made for AI tools."

## Ollama, Hugging Face and LLMs: what's what?
| Name | What it is | An LLM? |
|---|---|---|
| Qwen, Llama, Gemma, GPT, Claude | Trained models that predict the next token | Yes |
| Ollama | Software that runs models on your machine | No |
| Hugging Face | A website for sharing models (like GitHub for AI) plus Python libraries | No |

## Ollama vs Qwen
"Ollama is the runtime: it loads models, runs them on the GPU and serves an API. Qwen is the LLM itself, an open-weight model file. Like a JVM running a JAR."
