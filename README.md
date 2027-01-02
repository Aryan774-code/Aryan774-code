<p align="center">
  <img src="assets/banner.svg" alt="Aryan774-code — Python Developer, AI and Automation" width="100%">
</p>

<h3 align="center">「 コードで、退屈な仕事を自動化する 」</h3>
<p align="center"><i>Automating the boring work, one script at a time.</i></p>

<p align="center">
  <img src="assets/typing.svg" alt="Building tools around LLMs. Automating the boring work. Shipping tests with every repo." width="760">
</p>

<p align="center">
  <a href="#-character-sheet">Character sheet</a> ·
  <a href="#-koi-pond">Koi pond</a> ·
  <a href="#-training-log">Training log</a> ·
  <a href="#-episode-list">Episodes</a> ·
  <a href="#-arc-guide">Arc guide</a> ·
  <a href="#%EF%B8%8F-skill-tree">Skill tree</a> ·
  <a href="#%EF%B8%8F-how-i-build">How I build</a> ·
  <a href="#-contact">Contact</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-2a1145?style=for-the-badge&logo=python&logoColor=ffc2d9" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-2a1145?style=for-the-badge&logo=fastapi&logoColor=ffc2d9" alt="FastAPI">
  <img src="https://img.shields.io/badge/LLM%20apps-2a1145?style=for-the-badge&logoColor=ffc2d9" alt="LLM apps">
  <img src="https://img.shields.io/badge/Automation-2a1145?style=for-the-badge&logoColor=ffc2d9" alt="Automation">
  <img src="https://img.shields.io/badge/pytest-2a1145?style=for-the-badge&logo=pytest&logoColor=ffc2d9" alt="pytest">
  <img src="https://img.shields.io/badge/SQLite-2a1145?style=for-the-badge&logo=sqlite&logoColor=ffc2d9" alt="SQLite">
  <img src="https://img.shields.io/badge/GitHub%20Actions-2a1145?style=for-the-badge&logo=githubactions&logoColor=ffc2d9" alt="GitHub Actions">
</p>

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## 🌸 Character sheet

```yaml
name:       Aryan Singh
class:      Python Developer
guild:      AI & Automation
base:       India
status:     Freelance
main_quest: Build small, reliable tools around LLMs and everyday workflows
weapons:    [Python, FastAPI, asyncio, SQLite, pytest, Git, GitHub Actions]
techniques:
  - retrieval and RAG pipelines
  - tool-calling agents
  - LLM evaluation
  - web scraping and data extraction
  - workflow orchestration
```

I write Python that takes repetitive work off people's plates. Most of it falls into two arcs:

- **AI.** Putting language models to work safely: retrieval so answers come with sources, agents that call tools inside clear limits, and evaluation so "it seems better" becomes a number.
- **Automation.** The plumbing around it: pipelines that retry and resume, scrapers that behave, and extractors that turn messy documents into clean rows.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## 🎏 Koi pond

<p align="center">
  <img src="https://raw.githubusercontent.com/Aryan774-code/Aryan774-code/output/koi-pond.svg" alt="Animated koi pond drawn from my contribution calendar" width="100%">
</p>

My contribution calendar, redrawn as a pond. Every day I shipped something becomes a sakura petal on the water, brighter for busier days. A koi swims the pond one column at a time and eats the petals, leaving a ripple with each bite, then the pond refills and it starts again. The lily pads and the loose petals drifting on the breeze are scenery; only the round petals on the grid are real days.

It is drawn by [`scripts/koi_pond.py`](scripts/koi_pond.py), a standard-library Python script, and redrawn once a day by the [`koi-pond.yml`](.github/workflows/koi-pond.yml) workflow.

<details>
<summary>How it works</summary>

1. The workflow runs daily (and whenever the script changes).
2. The script asks the GitHub GraphQL API for the last year of contribution counts.
3. Counts are mapped to five petal shades, and a path is laid through every cell: down one week, up the next.
4. The koi follows that path with an SVG motion animation. Each petal fades at the moment the koi reaches it.
5. The finished SVG is pushed to the `output` branch, which this README embeds.

Preview it locally without a token:

```bash
python scripts/koi_pond.py --demo --out koi-demo.svg
```

</details>

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## 📜 Training log

<p align="center">
  <img src="https://raw.githubusercontent.com/Aryan774-code/Aryan774-code/output/stats.svg" alt="GitHub activity: contributions, commits and repositories" width="49%">
  <img src="https://raw.githubusercontent.com/Aryan774-code/Aryan774-code/output/languages.svg" alt="Languages across my public repositories" width="49%">
</p>

Real numbers, redrawn daily by the same workflow as the pond, using [`scripts/stats_cards.py`](scripts/stats_cards.py). The language mix counts source bytes across my public, non-fork repositories; notebook files are left out because their stored output would swamp everything else.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## 🎴 Episode list

Each project is a small, tested, readable codebase. Everything runs offline by default; LLM providers are optional plug-ins.

| Ep. | Project | Arc | What happens |
|:---:|---|---|---|
| 01 | [docuquery-rag](https://github.com/Aryan774-code/docuquery-rag) | AI | Ask questions over a folder of documents, with a BM25 retriever written from scratch and cited sources |
| 02 | [mini-agent](https://github.com/Aryan774-code/mini-agent) | AI | A minimal tool-calling agent loop that shows how agents work under the hood |
| 03 | [llm-eval-bench](https://github.com/Aryan774-code/llm-eval-bench) | AI | Score LLM outputs against datasets with exact match, F1, ROUGE-L and more |
| 04 | [llm-gateway](https://github.com/Aryan774-code/llm-gateway) | AI · Backend | One FastAPI endpoint in front of LLM providers, with auth, rate limits, caching and usage tracking |
| 05 | [flowrunner](https://github.com/Aryan774-code/flowrunner) | Automation | YAML workflows with dependencies, retries, parallel tasks and resume |
| 06 | [inbox-triage](https://github.com/Aryan774-code/inbox-triage) | Automation | Sort an inbox by priority and write a daily digest |
| 07 | [invoice-extractor](https://github.com/Aryan774-code/invoice-extractor) | Automation | Turn invoices into validated JSON and CSV |
| 08 | [scrapekit](https://github.com/Aryan774-code/scrapekit) | Automation | Config-driven scraping that respects robots.txt and rate limits |

**Want the details?** The [project guide](PROJECTS.md) covers what each one does, its limits and what changed in every version.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## 📖 Arc guide

### AI arc

<details open>
<summary><b>Ep. 01 · docuquery-rag</b> — answers with receipts</summary>

- Splits documents into overlapping chunks and ranks them with a BM25 retriever implemented from scratch.
- Every answer lists the source file and line range it came from.
- Runs with no dependencies and no network; an LLM client can be plugged in for generated answers.

```bash
docuquery index examples/docs
docuquery ask "Where are the logs stored?"
```
</details>

<details>
<summary><b>Ep. 02 · mini-agent</b> — the agent loop, with nothing hidden</summary>

- A `@tool` decorator builds JSON schemas from Python type hints.
- The loop runs model → tool calls → results → model, with a step limit and errors fed back to the model.
- Built-in tools are sandboxed: the calculator parses expressions with `ast` instead of `eval`, and file search cannot leave its folder.
- A scripted model makes every run reproducible, and each step is printed as a trace.

```bash
mini-agent run "What does the widget order come to?" --model scripted --script examples/demo.json --sandbox examples/sandbox
```
</details>

<details>
<summary><b>Ep. 03 · llm-eval-bench</b> — measure, don't guess</summary>

- JSONL datasets in, per-example scores and a Markdown report out.
- Metrics written from scratch: exact match, token F1, ROUGE-L, regex and contains.
- Concurrent runner with per-example error capture, so one failure does not sink a run.

```bash
evalbench run --dataset examples/qa_sample.jsonl --model rule:examples/rules.json --metrics exact_match,token_f1,rouge_l
```
</details>

<details>
<summary><b>Ep. 04 · llm-gateway</b> — one door for every model call</summary>

- FastAPI service with a single `POST /v1/chat` endpoint in front of pluggable providers.
- API-key auth with constant-time comparison, token-bucket rate limiting per key, and a TTL response cache.
- Usage per client is stored in SQLite and exposed at `GET /v1/usage`.
- Request IDs and structured JSON logs on every call; ships with a Dockerfile.
</details>

### Automation arc

<details open>
<summary><b>Ep. 05 · flowrunner</b> — pipelines that pick up where they fell</summary>

- Workflows are YAML: tasks, `needs`, retries with backoff, timeouts and `when` conditions.
- Validates the graph, detects cycles, and runs independent tasks in parallel.
- Run state lives in SQLite, so a failed run resumes from the failed task instead of starting over.

```bash
flowrunner run examples/etl_pipeline.yml
flowrunner resume <run-id>
```
</details>

<details>
<summary><b>Ep. 06 · inbox-triage</b> — the inbox, sorted before coffee</summary>

- Parses `.eml` files and mbox archives with the standard library.
- A transparent rule engine, configured in TOML, labels each message and gives it a priority score.
- Pulls out action items and dates, then writes a daily digest in Markdown and JSON.
</details>

<details>
<summary><b>Ep. 07 · invoice-extractor</b> — from paper trail to spreadsheet</summary>

- Extracts invoice number, dates, vendor, currency, line items and totals from text or PDF.
- Validates the arithmetic and flags invoices whose totals do not add up or whose dates are ambiguous.
- Batch mode over a folder, exporting JSON or CSV.
</details>

<details>
<summary><b>Ep. 08 · scrapekit</b> — scraping with manners</summary>

- A YAML recipe declares start URLs, CSS selectors, pagination and output.
- Async fetching that obeys robots.txt, rate-limits per host, retries with backoff and caches responses.
- Tested entirely against a bundled local site, so the suite never touches a real website.
</details>

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## ⛩️ Skill tree

```mermaid
flowchart LR
    PY([Python]) --> AI[AI arc]
    PY --> AU[Automation arc]

    AI --> RAG[Retrieval · docuquery-rag]
    AI --> AG[Agents · mini-agent]
    AI --> EV[Evaluation · llm-eval-bench]
    AI --> GW[Serving · llm-gateway]

    AU --> WF[Orchestration · flowrunner]
    AU --> EM[Email · inbox-triage]
    AU --> DOC[Documents · invoice-extractor]
    AU --> WEB[Web data · scrapekit]

    WEB -. feeds .-> RAG
    DOC -. feeds .-> RAG
    AG -. called through .-> GW
    EV -. scores .-> AG
    WF -. schedules .-> WEB
```

| Area | Tools I reach for |
|---|---|
| Language | Python 3.11+, type hints, dataclasses, asyncio |
| APIs and services | FastAPI, pydantic, uvicorn, httpx |
| AI | LLM APIs, retrieval (BM25), tool calling, evaluation metrics |
| Data | SQLite, JSON and JSONL, CSV, YAML, TOML |
| Scraping and parsing | BeautifulSoup, CSS selectors, regex, pdfplumber |
| Quality | pytest, GitHub Actions, small dependency lists |

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## ⚔️ How I build

- **Offline first.** Every project runs and tests without network access or API keys.
- **Small dependencies.** Standard library where it does the job.
- **Tests included.** Each repo ships a pytest suite and a CI workflow.
- **Readable over clever.** Type hints, docstrings, and modules small enough to read in one sitting.
- **Honest READMEs.** Limitations are written down next to the features.

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## 📮 Contact

- **Email:** [aryansingh070704@gmail.com](mailto:aryansingh070704@gmail.com)
- **GitHub:** [@Aryan774-code](https://github.com/Aryan774-code)

Open an issue on any repo if something breaks or could be better; I read them.

<p align="center">
  <img src="https://komarev.com/ghpvc/?username=Aryan774-code&label=VISITORS&color=e56aa0&style=for-the-badge" alt="Profile views">
</p>

<p align="center">
  <img src="assets/footer.svg" alt="Paper lanterns rising over the water at night. つづく… (to be continued)" width="100%">
</p>
