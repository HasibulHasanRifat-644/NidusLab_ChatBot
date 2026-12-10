# AI usage log (working notes; rewrite in your own words before submitting)

Add a line every time an AI tool helps. Note: tool, what it did, what you checked or changed.

| Date | Tool | What AI did | What I checked / changed myself |
| --- | --- | --- | --- |
| 7 Dec | Claude | Analysed the task PDF and the book; wrote a solution proposal | |
| 10 Dec | ChatGPT, Gemini, Perplexity, Claude | Wrote four competing proposals; Claude compared them | |
| 10 Dec | Claude | Wrote ingest/extract_dump.py | |

## AI mistakes found (candidates for the required "one mistake")
- Claude's first heading detector missed section "6.1 k-Nearest Neighbours" (title starts lowercase; number and title on separate lines). Found by re-checking PDF page 29.
- Claude's first fix for a spacing bug ("k -Nearest") broke heading and caption detection (sections dropped from 41 to 1). Found because the script prints expected vs actual counts.
- Gemini's proposal recommended Groq "Llama 3.3 / Mixtral"; both are shut down on Groq. Found by checking Groq's deprecations page.

## AI ideas rejected (candidates for the required "one idea")
- (fill in as you go)
