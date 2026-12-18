<div align="center">

# 🚨 Gongsiri (공시리)

### Reads Korean disclosures, prices and news so a retail investor sees pump-and-dump warning signs before buying in

<img src="https://img.shields.io/badge/Upstage-Solar%20Pro-7C3AED?style=for-the-badge" alt="Upstage Solar Pro"> <img src="https://img.shields.io/badge/OpenDART-disclosures-0EA5E9?style=for-the-badge" alt="OpenDART disclosures"> <img src="https://img.shields.io/badge/FastAPI-backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI backend"> <img src="https://img.shields.io/badge/Next.js-frontend-000000?style=for-the-badge&logo=nextdotjs&logoColor=white" alt="Next.js frontend">

[Journey](docs/JOURNEY.md)

</div>

| 🎯 Problem | 🛠️ What I built | 📈 Result |
|:--|:--|:--|
| The warning signs of a manipulated small cap are scattered over hundreds of pages, and no tool connects disclosures, prices and news | A watchlist agent: collect into one bundle, score six rules in code, let Solar explain each verdict, answer follow-ups from the same evidence | **Same data, same verdict**: the LLM never decides the risk level<br>Every sentence traceable to a disclosure, price or news item<br>A synthetic test exposed a double-counting rule |

| | |
| --- | --- |
| Context | Upstage AI Ambassador, 2nd cohort, team of three, March to May 2026 |
| My role | Data collection and normalisation pipeline (the AI-readable data bundle), Upstage Document Parse integration, the analysis workflow design (rules, then Solar, then report, then Q&A) |
| Team | [GoBeromsu](https://github.com/GoBeromsu) (agent runtime, infrastructure), Hyeonseo Jang (front end, product spec) |
| Stack | FastAPI, Next.js, a TypeScript agent runtime, Upstage Solar Pro and Document Parse, OpenDART, KRX, Naver Search API |
| Upstream | Forked from [GoBeromsu/gongsiri](https://github.com/GoBeromsu/gongsiri), where the team worked |

## 📌 Overview

Gongsiri is an AI agent that reads Korean corporate disclosures for retail investors and flags early signs of a pump-and-dump stock before the investor buys in. For each stock on a watchlist it gathers DART disclosures, KRX prices and volumes, news and broker reports into one data bundle. A rule-based checklist then scores six manipulation signals. Solar explains each verdict in plain Korean, and a grounded Q&A answers follow-up questions from the same evidence.

The core design choice is the split between rules and the LLM: **code decides whether a signal is present, and the LLM only explains why it matters.** The same bundle always gives the same risk level, and every sentence in the report can be traced back to a disclosure, a price series or a news item.

## 💡 Why this exists

> 📈 *A small cap changes its business purpose to "AI and secondary batteries", issues convertible bonds, swaps its largest shareholder, and doubles in a month with no earnings behind it. Each fact is public. Nobody lines them up for you.*

The warning signs of a pump and dump are well known. They are scattered across disclosures in different formats, financial tables and price charts, and the decisive detail is often in a table on page 40.

We compared existing tools: broker alerts notify but do not interpret, reading DART does neither, a general AI interprets only what you paste in, and broker research skips the small caps where manipulation happens.

The gap was not summarising one disclosure. It was **connecting everything into one context and returning a verdict with its evidence**.

**The question:** can an agent flag the pattern early, and prove every word of its warning?

## 🏗️ Architecture

```mermaid
%%{init: {"htmlLabels": false}}%%
flowchart LR
    W(["⭐ Watchlist<br/>every 30 min"]):::input --> COL["🧺 Collector"]:::ai
    D[("📄 OpenDART<br/>12 categories")]:::store --> COL
    K[("💹 KRX<br/>60 days of prices")]:::store --> COL
    N[("📰 Naver news")]:::store --> COL
    R[("📑 Broker PDFs<br/>Document Parse")]:::store --> COL
    COL --> B["📦 One normalised bundle"]:::rule
    B --> CL{"✅ 6 checklist rules<br/>fail, pass or unknown"}:::rule
    CL -- "0 to 1" --> OK["🟢 Normal"]:::out
    CL -- "2 to 3" --> CA["🟡 Caution"]:::out
    CL -- "4 or more" --> HI["🔴 High risk"]:::warn
    OK & CA & HI --> S["✍️ Solar explains why<br/>never decides"]:::ai
    S --> QA["💬 Grounded Q&A<br/>same bundle"]:::out
    classDef input fill:#FFF3E0,stroke:#FB8C00,stroke-width:2px,color:#E65100
    classDef ai fill:#EDE7F6,stroke:#7E57C2,stroke-width:2px,color:#4527A0
    classDef rule fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    classDef store fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    classDef out fill:#FCE4EC,stroke:#D81B60,stroke-width:2px,color:#880E4F
    classDef warn fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
    classDef hw fill:#ECEFF1,stroke:#546E7A,stroke-width:2px,color:#263238
```

1. **Collect.** OpenDART disclosures are tagged into 12 categories (convertible bonds, rights issues, capital reductions, largest shareholder changes, mergers and others), which the checklist uses directly. KRX daily prices and volumes come through a proxy with a local cache, so only new days are fetched; the monthly maximum return and the volume spike ratio are computed here. Broker report PDFs are found by web search, checked to be real PDFs, downloaded and parsed with Document Parse. Failed parses are tagged and filtered out instead of entering the bundle as error text.
2. **Check.** Six items are scored 1 (fail) or 0: change of business purpose, following a hot theme, capital structure change, abnormal price or volume surge, risky history (capital reduction, convertible bonds, largest shareholder change), and a surge without earnings. An item without enough data returns `unknown` rather than `pass`.
3. **Classify.** The sum gives the level: 0 to 1 normal, 2 to 3 caution, 4 or more high.
4. **Explain.** Solar receives the checklist, the disclosures, financials, prices and news, and writes why each item passed or failed. High-risk stocks get only a warning report; others get short-term (1 to 3 months) and long-term (6 to 12 months) analysis.
5. **Answer.** Follow-up questions are answered from the same bundle and checklist, with the same system rule: name what the data does not contain, and never recommend buying or selling.

## 🧭 Design decisions

| Decision | Alternative we rejected | Why |
| --- | --- | --- |
| Normalise every source into one `NormalizedDataBundle` | Let the agent call each API and read raw responses | DART XML, KRX price rows, news JSON and PDF reports have nothing in common. One schema gives the checklist, Solar and the Q&A the same input, and `missing_fields` says what could not be collected |
| Parse unstructured PDFs with Upstage Document Parse | Plain PDF text extraction | Broker reports carry their numbers in tables. Document Parse keeps the table structure as Markdown, which the LLM can read |
| Six rule-based checklist items first, Solar second | Ask the LLM whether the stock looks manipulated | An LLM verdict can change from run to run on identical data and can cite things that are not there. Rules are reproducible and testable, and the LLM is still good at explaining them |
| Report and Q&A share one grounding context | Answer follow-up questions with a fresh prompt | A fresh context could answer from different facts than the report, and add facts that were never collected |
| Output boundary: say what is missing, never recommend a trade | Free-form answers | A risk tool for retail investors must not become investment advice, and silence about missing data reads as safety |
| Back end owns all external access; the agent only sees curated context | Give the agent direct tool access to the web | Keeps keys, rate limits and data provenance in one place, and stops the agent from reading uncurated pages |
| Solar failure still returns the rule result | Fail the whole analysis | The checklist is useful on its own; the explanation is the part that can wait |

The full decision log is in [docs/JOURNEY.md](docs/JOURNEY.md).

## 🚀 Quick start

    cp .env.example .env        # UPSTAGE_API_KEY, DART_API_KEY, NAVER_CLIENT_ID, NAVER_CLIENT_SECRET
    make dev                    # back end :8000, agent :8787, front end :3000
    make stop

The back end alone:

    uv run --project backend uvicorn backend.main:app --reload --port 8000

Tests and the checklist evaluation below:

    python -m pytest tests backend/tests
    python eval/checklist_sanity.py

## 📊 Evaluation

> [!NOTE]
> There is no public set of confirmed manipulated stocks, so the evaluation checks correctness, reproducibility and sanity on a synthetic company, and reports the rule problems it found.

There is no public dataset of confirmed manipulated stocks, so the evaluation asks three narrower questions.

### 1. Is the pipeline correct and reproducible?

The repository has 97 automated tests covering DART parsing, KRX search, normalisation, the checklist, the analysis contract, routes and the dev database. On the fork's current state 94 pass. Of the 3 failures, two check an older interface (a removed `chat_json` helper and an older response shape) and one is a dev-database watchlist test. The checklist itself is deterministic by construction and has its own test, so the same bundle always yields the same level.

### 2. Does the checklist behave sensibly on a company that should come out clean?

`eval/checklist_sanity.py` runs the checklist on a **synthetic bundle for an invented large-cap** (`eval/fixtures/make_synthetic_bundle.py`). It has the same shape as a real collector output: 20 routine DART disclosures including one merger completion report, healthy financials, one day of prices and 10 neutral news items. Nothing in it looks like manipulation, so the expected answer is normal. Three variants each change one field to show which input moves the score. Output: [eval/checklist_sanity_result.txt](eval/checklist_sanity_result.txt).

| Case | Score | Level | What fired |
| --- | --- | --- | --- |
| A. Synthetic large-cap bundle | 2 | **caution** | One merger completion report fails two items, capital structure change and risky history |
| B. Same bundle without that report | 0 | normal | Nothing |
| C. Price history removed | 2 | caution | Price item correctly becomes `unknown` |
| D. Synthetic surge, +60 % in a month and 3.5x volume | 3 | caution | Price item fails as well |

This found four real problems.

1. **Double counting.** Capital structure change and risky history read the same list of disclosure categories, so one routine merger report counts twice and puts a large-cap in caution. A real risk signal on top of that (case D) still does not reach high.
2. **Thin data passes.** The bundle holds only one day of prices, as collector outputs often do. The price item returned `pass` with a return of 0, not `unknown`, because it only checks whether the series is empty. One day cannot show a surge, so this is silent missing data, the exact thing the output boundary is meant to prevent.
3. **The surge-without-earnings item only fires when financials are missing.** When financials exist, a price that outruns earnings is not checked at all.
4. **The capital structure item does not check the "new business at the same time" half of its definition.**

### 3. Does the explanation stay grounded?

Report and Q&A answers are generated from the same bundle with the rule "say what the data does not contain, never recommend a trade", and failed document parses are filtered out before they can be cited. Grounding was checked by reading generated reports during development, not with a metric, which is listed as a limitation.

### Limitations

- No labelled ground truth. Thresholds (a 50 % monthly return, 3x volume, two hot-theme mentions) are expert rules, not fitted values.
- One real company was checked end to end; small caps with actual warnings were not.
- Grounding of Solar's explanation is not measured automatically.

## 🔭 What came next

The MVP ran end to end for the Ambassador showcase: watchlist search and registration, scheduled disclosure checks, the six-item report and follow-up Q&A. After that the team moved the agent into its own runtime with skills for monitoring and report writing, and added a dev database and deployment configuration.

Roadmap, in the order the evaluation suggests:

1. **Fix the checklist findings above.** Give the two disclosure items separate category sets, require a minimum price history (for example 20 trading days) before the price item can pass, and compare price change against earnings change when financials exist.
2. **Build a labelled evaluation set.** KRX publishes market alert designations (investment caution, warning, risk) and administrative issue designations. Stocks designated in a period, matched with undesignated stocks of similar size, give positives and negatives to measure precision and recall and to tune thresholds.
3. **Measure grounding.** Check every number and document named in a Solar report against the bundle, and report the share that cannot be found.
4. **Product.** OAuth login, saved watchlists and push alerts, then chart-based anomaly detection on intraday data.

## 🗂️ Repository layout

| Path | Contents |
| --- | --- |
| `backend/collector/` | DART, KRX, Naver news, broker report search and download, Document Parse, normalisation |
| `backend/analyzer/` | Checklist engine, risk classification, Solar step, Q&A |
| `backend/schemas/bundle.py` | The `NormalizedDataBundle` schema |
| `agent/` | TypeScript agent runtime, scheduler, skills for monitoring and reports |
| `frontend/` | Next.js dashboard, watchlist, report and Q&A screens |
| `eval/` | Checklist sanity evaluation and its synthetic fixture |
| `docs/` | Team design documents (Korean) and [JOURNEY.md](docs/JOURNEY.md) |

## 🧠 What I learned

Most of the value was decided before any model was called. Once all five sources became one bundle with an explicit `missing_fields`, the rules, the report and the Q&A could agree with each other. The evaluation taught the opposite lesson too: a rule system is only as honest as its handling of missing data. A price check that passes on one day of history looks like evidence of safety, and that is worse than saying "unknown".
