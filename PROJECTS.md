# Project guide

Everything you need to know about the nine public repositories created on 28 December 2026 by [Aryan774-code](https://github.com/Aryan774-code).

**How to read this guide.** It describes the `main` branch on GitHub as of 2 January 2027. "New in this update" lists what the first update added on 28 December. "Round 2" lists what version 0.2.0 added on 29 December, "Round 3" what version 0.3.0 added later that day, "Round 4" what version 0.4.0 added after that, "Since round 4" what was added early on 31 December, and "Latest" the releases from later that day to 2 January 2027. The profile repository was not part of any of these rounds.

## At a glance

| Project | In one sentence | Command | Runtime dependencies |
|---|---|---|---|
| [docuquery-rag](#1-docuquery-rag) | Ask questions about a folder of documents and see where each answer came from | `docuquery` | None |
| [mini-agent](#2-mini-agent) | A small AI agent framework that shows how tool-calling agents work | `mini-agent` | None |
| [llm-eval-bench](#3-llm-eval-bench) | Score AI model answers against a set of expected answers | `evalbench` | None |
| [llm-gateway](#4-llm-gateway) | One controlled web API in front of AI providers | `llm-gateway` | FastAPI, pydantic, uvicorn |
| [flowrunner](#5-flowrunner) | Run multi-step jobs that retry, run in parallel and resume after a failure | `flowrunner` | PyYAML |
| [inbox-triage](#6-inbox-triage) | Sort emails by priority and write a daily digest | `inbox-triage` | None |
| [invoice-extractor](#7-invoice-extractor) | Turn invoices into checked JSON or CSV data | `invoice-extract` | None (pdfplumber for PDFs) |
| [scrapekit](#8-scrapekit) | Scrape websites from a config file while respecting their rules | `scrapekit` | httpx, BeautifulSoup, PyYAML |
| [Aryan774-code](#9-aryan774-code-profile) | The GitHub profile page and its self-updating artwork | None | None |

### Tests

Number of passing tests. "Now" is the fullest Linux run on GitHub for the newest version; a few more tests run only on Windows or in separate jobs.

| Project | First version | After the first update | After round 2 (0.2.0) | After round 3 (0.3.0) | After round 4 (0.4.0) | Now |
|---|---|---|---|---|---|---|
| docuquery-rag | 77 | 442 | 521 | 594 | 730 | 970 (0.8.0) |
| mini-agent | 107 | 186 | 285 | 365 | 458 | 608 (0.4.6) |
| llm-eval-bench | 98 | 219 | 298 | 520 | 697 | 914 (0.6.1) |
| llm-gateway | 40 | 89 | 171 | 261 | 410 | 486 (0.4.4) |
| flowrunner | 124 | 197 | 331 | 472 | 593 | 656 (0.4.5) |
| inbox-triage | 90 | 241 | 305 | 357 | 410 | 570 (0.4.3) |
| invoice-extractor | 83 | 195 | 278 | 388 | 432 | 759 (0.5.4) |
| scrapekit | 80 | 164 | 247 | 339 | 394 | 494 (0.4.3) |
| Aryan774-code | 0 | 25 | 25 (unchanged) | 25 (unchanged) | 25 (unchanged) | 25 (unchanged) |

## What the eight tools have in common

- **Language:** Python 3.11 or newer.
- **Licence:** MIT, so anyone can use, change and share them, including commercially, if they keep the licence notice.
- **Offline by default:** none of them needs an account or API key to try. scrapekit contacts whichever site you point it at, and its demo uses a bundled local site.
- **Tested automatically:** GitHub Actions runs each test suite on Python 3.11 to 3.14 on Linux, plus Windows, with lint, type and build checks. flowrunner is also tested on macOS.
- **Documented:** each has a tutorial, a reference for every option, a troubleshooting page, and security and contributing notes under `docs/` and the repository root.
- **Measured on made-up data:** the quality figures below come from synthetic test sets written alongside each tool. They show the tool does what it claims on those sets; they are not real-world accuracy.
- **Independent, and now usable together:** each works alone and none needs another to install. Since version 0.4.0 each has a documented JSON output (`docs/integration.md`) so other programs can run it, and a separate local `showcase` project runs all eight in one flowrunner workflow. The showcase is not on GitHub yet, and was last run with the versions of 31 December.
- **Maturity:** versions 0.4.3 to 0.8.0, and staying at 0.x: only the JSON shapes and exit codes in each `docs/integration.md` are promised not to change within a minor version such as 0.4.x. These are compact learning and portfolio projects, not hardened products.

### Install any of them

Each tool has a **Releases** page on GitHub with a ready-built package for its newest version. You can also install from a clone, as below.

**Do not install these by name with `pip install <project>`.** They are not published on PyPI, and unrelated packages by other people already use the names `scrapekit`, `llm-gateway`, `flowrunner` and `llm-eval-bench`. Install from a clone instead, replacing `<project>` with the repository name:

```bash
git clone https://github.com/Aryan774-code/<project>.git
cd <project>
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m pytest               # optional: run the tests
```

### Optional use of Claude

Five projects can call Anthropic's Claude: docuquery-rag, mini-agent, llm-eval-bench, llm-gateway and inbox-triage. It is off unless you choose it.

- You need your own `ANTHROPIC_API_KEY`, and **each call costs money**.
- The content being processed is **sent to Anthropic**: document passages, prompts or emails, depending on the tool.
- The default model is `claude-sonnet-5-6`.
- These connections are tested only with stand-ins, **never against the live service**. Try a small case first.

---

## AI projects

### 1. docuquery-rag

**What it does.** Reads a folder of text, Markdown, HTML, reStructuredText or JSON Lines files, finds the passages that best match your question, and replies with sentences from them. Every answer lists its source file and line numbers.

**Who it is for.** Anyone searching notes, guides or handbooks who wants to check the source, or anyone learning how retrieval works.

**How it works.** Files are cut into chunks of up to 120 words that follow headings and paragraphs. A BM25 ranking algorithm, written from scratch, scores the chunks by shared words. By default the tool quotes the best three sentences. Claude can write the answer instead.

```bash
docuquery index examples/docs
docuquery ask "Where are the logs stored?"
docuquery search "logs"
```

**In scope:** local text, Markdown, HTML, reStructuredText and JSON Lines files, keyword ranking, optional hybrid search, cited sources, JSON output.

**Not in scope:**
- Understanding synonyms: the question must share words with the text, unless you set up hybrid search.
- PDF or Word files, or fetching pages from the web.
- Large collections: it is designed for a few thousand chunks.
- Languages other than English, which are poorly supported.

**New in this update:**
- Chunks follow headings, paragraphs and sentences instead of cutting at a fixed word count.
- `docuquery search "words"` shows the matching passages without writing an answer.
- Re-indexing reuses files that have not changed.
- Bug fixes, including quotes that lost part of a number ("3.5 litres" became "5 litres").
- **Good to know:** answers come from the last index, so run `docuquery index` after editing documents.

**Round 2 (version 0.2.0):**
- `docuquery status` shows whether documents changed since the last index.
- `docuquery eval` measures how often the right source is found for a set of questions.
- `--source` and `--min-score` narrow `search` and `ask`.
- Fixes: `index` could overwrite an unrelated file, links could pull in files from outside the folder, and plurals such as "boxes" did not match "box".
- Search ranking can differ from earlier versions.

**Round 3 (version 0.3.0):**
- **Measured:** the right source is the top result for 77% of 62 answerable questions over 20 synthetic documents, and in the top three for 89%. Direct questions score 100%; reworded ones 60% at the top, the known weakness of keyword search.
- Fixes six bugs found by review and testing; more plural forms now match.
- Answers no longer quote lines from inside code blocks.

**Round 4 (version 0.4.0):**
- **Hybrid search, off by default:** keyword ranking can be combined with embeddings from a server you configure or an optional local library. **Tested only with a stand-in embedder, so the gain is not measured.**
- `--base-url` sends Claude calls to another address, such as llm-gateway.
- Every command has `--json`. `index` now exits with code 3, not 0, when it skipped a file.
- Fixes four bugs, including the Claude connection following a redirect to another host.

**Since round 4 (version 0.5.0):**
- **More file types:** also reads HTML, reStructuredText and JSON Lines files, with citations to lines of the original file. **Such files in a folder used to be ignored and are now indexed.**
- A line of a JSON Lines file that is not a JSON object is left out, and `index` then exits with code 3.
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.5.1 to 0.8.0):**
- **After updating, run `docuquery index <folder>` once**, with `--embedder` if you use `--hybrid`. Until then `ask`, `search`, `status` and `eval` stop with an error.
- **Security:** text hidden in an HTML page (the `hidden` attribute or an inline `display: none`) is no longer indexed. Text hidden by a style sheet still is.
- Answers no longer quote headings, so they can be shorter.
- Contractions count as one word: "I've lost my password" no longer matches pages because of "ve".
- Updating an index keeps its chunk settings and JSON Lines fields. Before, an update could silently drop records.
- HTML pages are read in the character set they declare, and a folder that cannot be read is reported.
- The accuracy figures of round 3 are unchanged.

### 2. mini-agent

**What it does.** Runs the basic AI agent loop: the model asks for a tool, the tool runs, the result goes back to the model, and this repeats until there is an answer. Every step is printed.

**Who it is for.** Developers who want to understand agents or build a small one without a large framework.

**How it works.** Any Python function becomes a tool by adding `@tool`. Built-in tools cover a calculator, a clock, file search, file reading and notes. A scripted model replays prepared replies, so demos give the same result every time.

```bash
mini-agent run "What does the widget order come to?" --model scripted --script examples/demo.json --sandbox examples/sandbox
```

**In scope:** tool calling, checking tool inputs, step limits, conversation memory, traces, and feeding errors back to the model.

**Not in scope:**
- Real reasoning in the default mode: the scripted model only replays a file.
- Streaming.
- Strong isolation: file tools are limited to one folder, but **tools you add run with your full permissions**.

**New in this update:**
- Human approval before chosen tools run: `--require-approval TOOL`, or `all`. If nobody can answer, the call is denied. No tool needs approval unless you ask for it.
- A `read_file` tool, limited to the chosen folder.
- Structured (nested) tool inputs using dataclasses.
- Bug fixes, including a calculation that could freeze the program and long conversations that lost their task.
- **Good to know:** `read_file` is on by default and the default folder is the current one, so point `--sandbox` at a folder without secrets such as `.env` files.

**Round 2 (version 0.2.0):**
- **Hidden files are off limits by default.** `search_files` and `read_file` skip files and folders whose names start with a dot, such as `.env`; `--include-hidden` turns them back on.
- Tools can run at the same time with `--parallel-tools N` (off by default).
- The trace prints live, and `--trace-out FILE` saves it with timings.
- Fixes: tool calls that were dropped while the run reported success, error messages that ignored the size limit, and scripts with mistakes that were silently accepted.

**Round 3 (version 0.3.0):**
- **Measured:** 17 of 17 scripted end-to-end scenarios pass, covering every built-in tool and the main failure paths.
- Fixes eight bugs found by review and testing, including a malformed model reply that crashed the run.
- A run stopped with Ctrl-C now leaves a complete trace file.

**Round 4 (version 0.4.0):**
- **`run --json` output changed:** it is now one object, with the old event list under `trace`, and it never asks for approval (the default is to refuse).
- Optional tools that search documents with docuquery and read invoices with invoice-extractor, by running those programs.
- `--base-url` sends Claude calls to another address.
- 20 of 20 scripted scenarios pass. Fixes three bugs around a full disk or closed output.

**Since round 4 (version 0.4.1):**
- **Security:** programs started by the two optional tools no longer see your other passwords and keys, such as `OPENAI_API_KEY` or `GITHUB_TOKEN`.
- **Fixed on Windows:** the full location of the invoice folder could reach the model in some messages.
- A gateway's refusal (403) is no longer reported as a bad key.
- `--docuquery-index` searches an index file in another place.
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.4.2 to 0.4.6):**
- **Security:** the location of the document index, the folder Python is installed in and, on Windows, folders with accented names are hidden from the model in error messages. They could contain your user name.
- `search_files` says when there are more matches than it returned, and returns only whole lines.
- A cancelled model, tool or hook no longer ends the whole program.
- **On Windows, `--json` is now always UTF-8** when sent to a file or another program.
- 21 of 21 scripted scenarios pass.

### 3. llm-eval-bench

**What it does.** Runs a set of questions through a model, scores the answers against the expected ones, and writes a Markdown and a JSON report.

**Who it is for.** Anyone changing a prompt or model who wants numbers instead of "it looks better".

**How it works.** The dataset is a JSONL file with one question and its expected answer per line. Questions run several at a time, and one failure does not stop the rest.

| Metric | What it checks |
|---|---|
| `exact_match` | The answer is the same after ignoring case, punctuation and articles |
| `contains` | The expected answer appears inside the output |
| `regex_match` | The output matches a pattern |
| `token_f1` | How many words overlap, ignoring order |
| `rouge_l` | How many words overlap, in order |
| `llm_judge` | Claude's score against a rubric (optional, costs money) |

```bash
evalbench run --dataset examples/qa_sample.jsonl --model rule:examples/rules.json --metrics exact_match,token_f1,rouge_l
```

**In scope:** single-question datasets, five text metrics, an optional metric judged by Claude, parallel runs, reports.

**Not in scope:**
- Judging meaning with the text metrics: a correct answer in different words scores low. The optional `llm_judge` metric does judge meaning.
- Multi-turn conversations or tool use.
- Languages without spaces between words.

**New in this update:**
- `evalbench compare OLD NEW` shows which answers improved or got worse between two reports.
- `--fail-under metric=value` makes an automated build fail when a score is too low.
- 95% confidence intervals show how much a score could vary by chance.
- Ten bug fixes. The most serious gave an empty answer full marks when the expected answer was "A", and treated "-5" and "5" as equal.
- Some scores will differ from version 0.1.0 because of those fixes.

**Round 2 (version 0.2.0):**
- **Scores can differ from earlier versions.** Wrong answers such as "U.S." for "U.S.A." no longer get full marks, and "1,000" now matches "1000". Reports record the tool version, and `compare` warns when versions differ.
- Results are saved after every question, and `--resume` continues an interrupted run.
- `--group-by KEY` gives scores per group, and `evalbench rescore` re-scores a saved report without calling the model.
- A bad output folder or bad pattern is caught before any model call.
- Dangerous regex patterns are refused by a simple check that does not catch every case.

**Round 3 (version 0.3.0):**
- **Measured:** `token_f1` and `rouge_l` agree with 25 of 25 hand-worked cases each. `exact_match` agrees with a human judgement on 74 of 77 answer pairs.
- `regex_match` now has a real time limit (2 seconds by default), at the cost of slower matching.
- Fixes `--resume` with `--limit` discarding saved results.
- **Scores for decimals and fractions change again:** "3.14" no longer matches "3 14".

**Round 4 (version 0.4.0):**
- **`llm_judge` metric, off by default:** asks Claude to score an answer against a rubric from 1 to 5. Judged scores are not repeatable. **Run only against a stand-in, so there is no agreement figure**; a 40-item set and a `calibrate` command let you check it with your own key.
- **`command` model:** scores the output of any program, with examples for docuquery and mini-agent.
- **Scores change:** a backtick now counts as punctuation.
- Fixes four bugs found by review.

**Since round 4 (still version 0.4.0):**
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.5.0 to 0.6.1):**
- **Scores change in 0.5.0, 0.6.0 and 0.6.1.** Run `evalbench rescore` on old reports before comparing them. The fixes cover the answer "A" before a line break, articles next to bold text, contractions, numbers followed by a comma, negative amounts such as "-$5", and exponents such as "10²".
- **Security:** on Windows, a question could run a command when a `command` model was a `.cmd` or `.bat` file. That combination is now refused.
- A metric that fails no longer sets the other scores of that question to 0.
- The time limit of a `command` model now also ends the processes it started.
- **Measured:** `exact_match` agrees with a human judgement on 88 of 91 answer pairs. Some pairs were added for bugs fixed in these versions, so this is not an independent figure.

### 4. llm-gateway

**What it does.** A small web service that sits between your applications and an AI provider. Apps call one address with their own key. The gateway handles access, rate limits, caching and usage records.

**Who it is for.** Teams with several apps calling an AI model that want the provider key kept in one place and usage tracked per app.

**How it works.** Each request passes a key check, a rate limit and a cache before reaching the provider. Usage is stored in SQLite. A mock provider is the default, so it runs without an AI account.

| Endpoint | Purpose |
|---|---|
| `POST /v1/chat` | Send a chat request |
| `POST /v1/messages` | Send a request in the format of the Claude API, streaming included |
| `GET /v1/usage` | See usage for your key |
| `GET /healthz` | Check that the service is running |
| `GET /metrics` | Monitoring data for Prometheus, protected by its own token |

```bash
export GATEWAY_API_KEYS="demo:demo-secret-123"
llm-gateway --port 8765
```

**In scope:** per-app keys, rate limiting, caching, usage in tokens, streaming on `/v1/messages`, structured logs, a mock and a Claude provider.

**Not in scope:**
- Running several copies that share limits: each copy keeps its own.
- Streaming on `/v1/chat`: only `/v1/messages` streams.
- HTTPS: put it behind a reverse proxy.
- Real billing: costs are estimates from prices you supply.

**New in this update:**
- Limits on models and monthly tokens for each key. The gateway serves one model at a time, so a model list only allows or blocks a key.
- A protected `GET /metrics` endpoint for Prometheus monitoring.
- Separate caches for each app by default. Set `GATEWAY_CACHE_SCOPE=shared` to share cached answers between apps, as before.
- Nine bug fixes, including a bad setting that could turn off rate limiting and malformed input that caused server errors.
- Monthly budgets can be slightly overshot, because token use is known only after a reply.

**Round 2 (version 0.2.0):**
- Cost estimates in `/v1/usage` when you set prices with `GATEWAY_PRICES`, plus a `?since=` filter.
- Apps can choose a model per request from the list their key allows.
- The Docker image is built and health-checked by GitHub Actions on every change.
- **Stricter by default:** the `/docs` pages are off unless `GATEWAY_DOCS=1`, bodies over 1 MiB are refused, and bad settings stop start-up.
- **Ten bad keys in a minute block that address, valid keys included.** Behind a reverse proxy all callers share one address, so raise or turn off `GATEWAY_AUTH_FAILURE_LIMIT` there.
- Fixes: free unbilled answers after a failed usage write, and identical requests arriving together each being sent to the provider.
- Provider errors keep their meaning: 429, 400 and 504 instead of 503 and 502.

**Round 3 (version 0.3.0):**
- **Measured on one laptop against the mock provider:** about 630 to 700 requests a second, roughly double version 0.2.0. Rate limits and failed-login blocking held exactly under load; monthly budgets overshot slightly, as documented.
- `GATEWAY_TRUSTED_PROXIES` lets the failed-login limit see real client addresses behind a reverse proxy. **A proxy on the same machine must now be listed there.**
- Usage is written faster; a power cut can lose the last few usage rows.
- Fixes four bugs found by review.

**Round 4 (version 0.4.0):**
- **Works as a Claude address:** a new `/v1/messages` endpoint lets the official SDK, and the four sibling tools that call Claude, use the gateway as their base URL.
- **Streaming replies** on that endpoint. A streamed reply is billed when it ends; a client that disconnects is billed for what had been reported.
- `check` and `usage` commands with JSON output.
- Fixes a spent budget making the SDK wait until next month before retrying.
- Tested with the real SDK against the mock provider only, never against the live service.

**Since round 4 (version 0.4.1):**
- Exits with code 0 when stopped with `SIGTERM`.
- `--json` prints a line with the address and port once the server is listening.
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.4.2 to 0.4.4):**
- **Security, update if you use the Claude provider:** in 0.4.0 and 0.4.1 a caller could get round a key's model list and token cap on `/v1/messages`. The usage table shows whether that happened.
- **An app with a monthly budget can have 40 unfinished streams at a time**; more have to wait. Before, streams could overshoot a budget without limit.
- A stream is cancelled at once when the app hangs up before the first reply.
- Requests that are too large or have a wrong key now get a clear answer instead of a network error.
- Identical requests no longer wait for each other one by one when the answer cannot be cached.

---

## Automation projects

### 5. flowrunner

**What it does.** Runs a job made of several steps described in a YAML file. Independent steps run in parallel, failed steps retry, and a failed job can resume without repeating the steps that worked.

**Who it is for.** Anyone with chained scripts, such as data pipelines or reports, who does not want to run a full platform like Airflow.

**How it works.** The file is checked first, including for circular dependencies. Each step runs as its own process, so it can be timed out safely. Progress is saved to SQLite after every change.

```bash
flowrunner validate examples/etl_pipeline.yml
flowrunner run examples/etl_pipeline.yml
flowrunner status
flowrunner logs <run-id>
flowrunner resume <run-id>
```

**In scope:** shell and Python steps, dependencies, retries, timeouts, conditions, resume, and interval or cron schedules.

**Not in scope:**
- Several machines or a web interface.
- Running in the background: the scheduler stops when its terminal closes.
- Catching up on runs missed while it was off.
- Hundreds of tiny steps: starting each process adds overhead.

**Good to know:** workflow files run commands on your computer, so run only files you trust.

**New in this update:**
- Clean-up and alert steps: `trigger: always` or `trigger: on_failure`. A successful clean-up does not hide the failure.
- `flowrunner logs RUN_ID [TASK]` shows the saved output of each step.
- A lock stops two processes from running the same job at once, and it clears itself after a crash.
- Bug fixes, including scheduled jobs running at the wrong hour when clocks change, and repeated step names silently dropping a step.
- Checks are stricter, so a workflow file with duplicate names that used to run may now be rejected.
- When a job is resumed, `always` and `on_failure` steps can run again even if they succeeded before.

**Round 2 (version 0.2.0):**
- `flowrunner prune` deletes old runs.
- Cron accepts names and shortcuts such as `MON-FRI` and `@hourly`; retries can add random jitter.
- Tasks get a polite stop signal and a grace period before being killed (Linux and macOS; Windows still kills at once). Background processes left by a step are cleaned up.
- `status` shows a crashed run as interrupted.
- **Stricter checks:** parameter names such as `my-param` are rejected, and list values reach steps as JSON.
- Fixes: a file named like a standard Python module beside the workflow could break Python steps, and resume could keep stale results.

**Round 3 (version 0.3.0):**
- **Measured:** a workflow killed at 258 different points and resumed always reached the same result as an uninterrupted run.
- Fixes eight bugs found by review and testing, including a half-written log line after a crash.
- Tests now pass on macOS as well as Linux and Windows.

**Round 4 (version 0.4.0):**
- **Runs other programs well:** a step can capture a command's JSON output and pass parts of it to later steps, name files it must produce, and start a helper process (such as a local server) that is stopped when the run ends.
- **`${{` is now special** in several workflow fields.
- Ctrl+Break on Windows stops a run cleanly.
- **Limit:** if flowrunner itself is force-killed, a helper it started keeps running.
- macOS was not tested in this round: GitHub cancelled the job for lack of machines. It has been tested again since.

**Since round 4 (version 0.4.1):**
- `ok_exit_codes` names the exit codes of a step that count as success.
- `ready: {http: URL}` waits until a helper answers on a web address.
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.4.2 to 0.4.5):**
- **Security on Windows:** a value passed to a `.cmd` or `.bat` file could run as a command. Unsafe values are now refused, and so are some harmless ones such as `Q&A`.
- **On Windows, a `shell:` text with several lines is refused.** Before, only its first line ran and the step counted as a success.
- A server left over from an earlier run is no longer mistaken for the helper, and an old `ready` file no longer counts.
- After a resume, steps wait until their helper is ready.
- `is` and `is not` in conditions now compare values, so some conditions can give a different result.
- A running `schedule` picks up changes to its `schedule:` block.

### 6. inbox-triage

**What it does.** Reads saved emails, puts each into a category, scores its priority from 0 to 100, pulls out action items and dates, and writes a digest.

**Who it is for.** Anyone who wants a quick, explainable overview of exported email.

**How it works.** Rules in a TOML file decide the category, and the digest shows which rules matched. The default categories are `urgent`, `action-needed`, `invoice`, `newsletter`, `spam-like` and `personal`. You can write your own rules.

```bash
inbox-triage run samples --out digest.md
```

**In scope:** `.eml` files, folders of them, mbox archives and Maildir folders; Markdown, JSON and HTML digests; custom rules.

**Not in scope:**
- Connecting to Gmail, Outlook or any live mailbox.
- Sending, moving or deleting email: it only reads files.
- Real spam protection: `spam-like` is only a label.
- Languages other than English.

**Good to know:** accuracy has been measured only on synthetic emails, not on real mailboxes. The optional `--llm` mode sends your email content to Anthropic.

**New in this update:**
- Groups messages by conversation.
- Raises or lowers priority for chosen senders or domains. It checks the real address, not the display name, but sender addresses can still be forged.
- `--html digest.html` writes a web page version, with all email content made safe to display.
- Lists due dates as overdue, due today or upcoming. This is based on keywords, so it can miss some.
- Bug fixes, including single malformed emails that stopped the whole run, and missed attachments.

**Round 2 (version 0.2.0):**
- Reads Maildir folders and mbox files without an extension (files on disk only).
- `--since`, `--until` and `--tz` choose a date range; rules can match a header's value.
- Duplicate copies of a message are counted once and reported.
- Messages over 25 MiB are skipped by default.
- **Priorities can differ from earlier versions:** scoring now matches the documented formula, and phrases such as "5 may be" are no longer read as dates.

**Round 3 (version 0.3.0):**
- **Measured:** 86% of 108 synthetic emails land in the right category. Invoices are the most reliable; personal mail is the weakest.
- Rules files with misspelt settings are refused instead of silently ignored.
- `--digest-date` fixes the date a digest is written for.

**Round 4 (version 0.4.0):**
- `--json -` writes the digest to standard output. **A run that skipped any message now exits with code 3, not 0.**
- `--llm-base-url` sends Claude calls to another address. Redirects are no longer followed, which could have forwarded mail content to another host.
- **Measured:** 87% of 108 synthetic emails (94, up from 93). Only one miss was a rule bug; the rest are limits of keyword rules.
- Rules no longer read quoted earlier messages in a reply.

**Since round 4 (still version 0.4.0):**
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.4.1 to 0.4.3):**
- **Results can change for ordinary mail:** a reply is no longer filed by the message it quotes, in more mail styles and in six more languages.
- Forwarded messages are read whole, including their action items and due dates, also behind tags such as `[EXTERNAL]`.
- Phrases that the mail program wrapped over two lines are found. In your own patterns, write `\s` instead of a space for this.
- A match can no longer run from the subject into the body.
- A number after a date is read as a year only from 1960 to 2099.
- The accuracy figure is unchanged: 94 of 108 synthetic emails.

### 7. invoice-extractor

**What it does.** Pulls the invoice number, dates, vendor, customer, currency, line items and totals out of invoices, then checks that the numbers add up.

**Who it is for.** Anyone typing invoice data into spreadsheets by hand.

**How it works.** It uses text patterns and layout rules, not AI. When something is missing, ambiguous or does not add up, it adds a warning instead of hiding the problem.

```bash
invoice-extract samples/invoices --format csv --out out/invoices.csv
```

**In scope:** text files, PDFs that contain real text, single files or folders, JSON and CSV output.

**Not in scope:**
- Scanned or photographed invoices: there is no text recognition (OCR).
- Labels in languages other than English.
- Several invoices in one file.
- Unusual table layouts.

**Good to know:** accuracy has been measured only on synthetic sample invoices, not on real ones, so **check the results before using them for payments or accounts**. Dates like `03/04/2026` are read as month/day unless you add `--dayfirst`.

**New in this update:**
- Reads several tax lines, such as CGST and SGST, and checks that they add up.
- Reads more table layouts and number formats, including Indian (`1,20,000.00`) and `1 234,56`. Doubtful values get a warning.
- Credit notes keep their minus sign. Before, a refund looked like a charge.
- A damaged file is skipped instead of stopping the whole folder.
- Text that a spreadsheet could run as a formula is made safe in CSV files.
- CSV files gain six new columns at the end, and JSON gains a `taxes` list.
- Withholding tax and reverse-charge notes are read in English only.

**Round 2 (version 0.2.0):**
- **Accuracy measured on the bundled samples:** 177 of 180 fields correct over 12 synthetic invoices. This is not a real-world figure.
- Reads "Round off" lines, tax-inclusive totals and credit notes with their own numbers.
- Multi-page tables are joined when the header repeats.
- Handles currencies without decimals, such as JPY, and `3.000` as three thousand in European-style documents.
- JSON and CSV gain `document_type`, `tax_inclusive` and `rounding`. A JSON schema is published with `--schema`.
- Files over 2 MB are skipped unless you raise `--max-bytes`.

**Round 3 (version 0.3.0):**
- **Measured:** 96.7% of fields correct on 8 synthetic invoices written after the fixes. The main set of 33 scores 100%, but the tool was fixed against that set, so the smaller figure is the fairer one.
- Fixes six bugs found by review and testing, including an invoice that mentioned a credit note being treated as one.
- Large files are several times faster.

**Round 4 (version 0.4.0):**
- **Measured:** 99.0% of fields correct (297 of 300) on 20 new synthetic invoices written before the tool was run on them. After two fixes made for those files the score is 100%, which is no longer an independent figure.
- `--json` gives one result for a file or folder; one unreadable file no longer hides the rest, and the run exits with code 3.
- The command is also available as `invoice-extractor`.

**Since round 4 (version 0.5.0):**
- **Reads withholding tax (such as TDS) and reverse-charge notes**, English only. Six new JSON fields appear only on invoices that have one; all 63 other bundled samples give the same output as before.
- **Not measured independently:** the eight new samples were written together with the code.
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.5.1 to 0.5.4):**
- **Fixes wrong names, dates and numbers that came without a warning** in common layouts: labels side by side, PDF columns that ran together, and order dates taken for the invoice date.
- **A field can now be empty with a "not found" warning** where a wrong value was given before. With `--strict` this makes the run fail.
- A credit note no longer gets the number or date of the invoice it corrects.
- More date styles are read, such as `Friday, 15 January 2027` and `15 Jan 27`.
- Fixes misread withholding and reverse-charge lines.
- The accuracy figures of rounds 3 and 4 still apply: the output of the bundled samples is unchanged.

### 8. scrapekit

**What it does.** Collects structured data from web pages. You describe the pages and fields in a YAML "recipe", and it writes a CSV or JSON Lines file.

**Who it is for.** Anyone who needs data from simple web pages they are allowed to scrape.

**How it works.** It downloads pages slowly by design: one request per second per site by default. It obeys each site's `robots.txt`, with no option to turn that off. It retries failures and caches pages.

```bash
scrapekit serve examples/site        # terminal 1: local demo site
scrapekit run examples/books.yml     # terminal 2: run the example
```

**In scope:** normal HTML pages, CSS selectors, "next page" links, numbered pages, detail pages, caching, retries, recipe checking.

**Not in scope:**
- Pages built with JavaScript.
- Sites that need a login.
- Very large crawls: items are written as they arrive, but the record of visited addresses still grows in memory.

**Good to know:** following `robots.txt` does not replace permission. Check each site's terms and the privacy laws that apply. The tool has been tested only against its bundled demo site.

**New in this update:**
- Collects extra fields from each item's detail page.
- Follows numbered pages such as `?page=2`.
- `--report path.json` records what happened to every address.
- Closes gaps where some unusual links got past `robots.txt`, and stops requests going out in bursts.
- If no page can be fetched, for example because the site is down, the run now fails and keeps your previous results. Before, it could replace them with an empty file.
- Pages over 10 MiB are refused unless you raise the limit.

**Round 2 (version 0.2.0):**
- **Stricter politeness:** a `robots.txt` that answers "too many requests" now blocks the site instead of allowing everything, rules match the exact tool name, and very long crawl delays skip the site.
- Results are written page by page, so an interrupted run keeps a valid partial file, and `run --resume` continues it.
- Unchanged pages are re-checked cheaply instead of downloaded again.
- Start addresses can come from a sitemap.
- Addresses containing passwords are rejected.
- Some recipes that used to load are now rejected by stricter checks.

**Round 3 (version 0.3.0):**
- **Measured:** 67 of 68 expected items collected across 9 synthetic test sites, and no request sent sooner than the site's delay allows.
- **Politeness fix:** a site's requested delay was not applied to the first page.
- Runs stop at 10,000 pages unless you raise the limit.
- Fixes passwords in addresses leaking into some error messages, and eight other bugs found by review and testing.

**Round 4 (version 0.4.0):**
- **Retry failed pages:** `--retry-failed` takes an earlier run's report and fetches only what failed, still obeying `robots.txt` and delays.
- `demo-site` serves the bundled practice site on this computer only, so the tool can be tried with no network.
- `run --json` and `-o -` for use by other programs. **`-o -` now means standard output, not a file named `-`.**
- Fixes a report file being allowed to overwrite a run's partial results.

**Since round 4 (version 0.4.1):**
- **Security:** a recipe's name can no longer make the output land outside the output folder.
- A release is only published after the same tests, lint and type checks have passed on GitHub.

**Latest (versions 0.4.2 and 0.4.3):**
- **Retries no longer overwrite earlier results:** each one writes a new file, such as `books.retry.csv` and then `books.retry2.csv`.
- A resumed run remembers which pages failed before the interruption, so they can be retried.
- **Without an output path in the recipe, `-f jsonl` now writes to `out/<name>.jsonl`.** It used to overwrite the CSV file.
- Text in many more encodings is read correctly, including Chinese, Japanese and Korean ones. Cached pages keep their old text until you use `--refresh`.
- Long lists with unclosed `<li>` tags are read in a fraction of a second instead of about 15.

---

## Profile

### 9. Aryan774-code (profile)

**What it does.** Its README is what visitors see at [github.com/Aryan774-code](https://github.com/Aryan774-code). It introduces the developer and links to the eight projects.

**How it works.** Two Python scripts draw the images from public GitHub data: an animated koi pond of the past year's contributions, and cards for activity and languages. A daily GitHub Actions job redraws them.

```bash
python scripts/koi_pond.py --demo --out koi-demo.svg
python scripts/stats_cards.py --demo --out-dir preview
```

**In scope:** the profile page, its artwork and the daily refresh.

**Not in scope:** it is not a reusable tool. It has no licence file, so others have no clear permission to reuse its code or artwork.

**New in this update:**
- Fixes the koi animation, which stopped working for the current week's petals from Tuesday to Saturday.
- Shows the stats cards even where animation is not supported. They were blank before.
- Handles GitHub outages cleanly and counts more than 100 repositories correctly.
- Respects the "reduce motion" setting in the pond and stats cards.
- Adds 25 tests and an automatic test job.

---

## Which one do I need?

| I want to... | Use |
|---|---|
| Search my documents and see sources | docuquery-rag |
| Learn or build an AI agent | mini-agent |
| Measure whether a prompt or model improved | llm-eval-bench |
| Control and track AI use across apps | llm-gateway |
| Automate a job with several steps | flowrunner |
| Get an overview of saved email | inbox-triage |
| Turn invoices into spreadsheet data | invoice-extractor |
| Collect data from web pages | scrapekit |

## Terms used here

| Term | Meaning |
|---|---|
| Agent | An AI model that can use tools in a loop to complete a task |
| API key | A secret code that identifies you to a service; never share or publish it |
| BM25 | A standard method for ranking text by keyword match |
| Cache | Saved results that avoid repeating the same work |
| JSONL | A text file with one JSON record per line |
| LLM | Large language model, such as Claude |
| RAG | Retrieval-augmented generation: finding relevant text first, then answering from it |
| Rate limit | A cap on how many requests are allowed in a period |
| robots.txt | A file where a website says what automated tools may visit |
| SQLite | A small database stored in a single file |
| Token | A piece of text, roughly part of a word, used to measure AI usage |
