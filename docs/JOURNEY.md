Engineering journey
===================

The decision log behind Gongsiri, from the problem definition to the evaluation that found the checklist's weak spots.

| Stage | Question | Outcome | Next decision |
| --- | --- | --- | --- |
| 1 | What do retail investors actually lack? | Alerts exist, interpretation and connection do not | Target connected risk detection, not summaries |
| 2 | What should the agent read? | Five sources in five formats | One normalised data bundle |
| 3 | How to read broker PDFs? | Numbers live in tables | Upstage Document Parse with defensive parsing |
| 4 | Who decides the risk? | LLM verdicts are not reproducible | Rule checklist first, Solar explains |
| 5 | How to answer follow-ups? | Fresh prompts drift from the report | Shared grounding context and an output boundary |
| 6 | Where do tools run? | Agent web access is hard to control | Back end owns external access |
| 7 | Does it work on a real company? | Large-cap scored caution | Four checklist fixes and a labelled set |


1. From "summarise disclosures" to "connect the evidence"
--------------------------------------------------------

The first idea was a disclosure summariser. Mapping how an investor actually checks a stock changed it: confirm a disclosure, look for related information, judge the risk, then dig further. Each step used a different tool, and none of them connected disclosures with prices, financials and news. A convertible bond issue on its own is normal financing; a convertible bond issue right after a change of business purpose into a hot theme, with a price surge and no revenue, is the classic pattern. The problem was redefined as linking scattered data into one analysis context and returning a verdict with its evidence.


2. Five sources, one bundle
---------------------------

The sources disagree on everything: DART returns XML and JSON with Korean report names, KRX returns daily rows, Naver returns news snippets, broker reports are PDFs. Letting the agent call each API and reason over raw responses would put format handling inside every prompt. Instead, everything is normalised into one `NormalizedDataBundle`: company, disclosures with a category tag, financials, price and volume with derived signals, news, parsed reports, and `missing_fields`.

Decisions inside the collector came from failures along the way.

1. Disclosure report names vary, so the collector tags them into 12 categories once, and the checklist matches categories instead of re-parsing names.
2. Price collection repeated the same calls on every run, so KRX data is cached locally and fetched incrementally.
3. Web search for broker reports returned pages that only looked like PDFs, so files are verified as real PDFs before download.


3. Reading broker reports
-------------------------

The useful content of a broker report (earnings estimates, target prices, risk notes) sits in tables. Plain text extraction flattens tables into unreadable sequences of numbers. Upstage Document Parse returns Markdown with tables intact. Its response format differed between documents, so parsing falls back in order through Markdown, text, pages and elements. A failed parse is tagged with an `UPSTAGE_ERROR:` prefix and filtered out, because an error message that slips into the bundle would later be quoted by the LLM as if it were report content.


4. Rules decide, the LLM explains
---------------------------------

Asking an LLM "does this look like a manipulated stock?" gives a fluent answer that can change on the next run with identical data, and it can cite evidence that is not there. For a tool that warns people about their money, reproducibility matters more than nuance. The six known warning signs became rule-based checklist items, each returning pass, fail or unknown with its evidence. The sum gives the level (normal, caution, high), and the level decides the report type. Solar's job is narrower: given the verdicts and the raw context, explain why each item passed or failed. If Solar fails, the rule result is still returned.


5. One context for the report and the questions
----------------------------------------------

Sending a follow-up question with a fresh prompt was the simple option, but then the answer is built from a different context than the report it follows, and nothing stops it from adding facts that were never collected. The fix was to make the report and the Q&A share one grounding context: the same bundle and the same checklist. The system prompt sets the boundary: state what the data does not contain, and never recommend buying or selling.


6. Keeping tools behind the back end
-----------------------------------

As the agent gained skills, it was tempting to let it fetch pages directly. That would scatter API keys, ignore rate limits and lose track of where a fact came from. The architecture fixed one control boundary: the front end only talks to the back end, the back end owns every external call, and the agent is a leaf service that calls internal APIs and reads curated context.


7. Testing on a real company
----------------------------

With the pipeline working, the obvious check was a company that should come out clean. A bundle for a large-cap with routine disclosures, healthy financials and no market-alert designation scored 2: caution. (The repository reproduces it with a synthetic bundle for an invented company.) Varying one field at a time (`eval/checklist_sanity.py`) explained why.

1. One merger completion report failed two items, because capital structure change and risky history read the same disclosure categories.
2. The bundle had a single day of prices, and the price item still passed with a return of 0. It only returned unknown when the series was completely empty.
3. The surge-without-earnings item only fires when financials are missing, so a price running ahead of real earnings is never checked.
4. The capital structure item does not check the simultaneous new business that its title describes.

None of these would show up in unit tests, because each rule does what its code says. They only appear when the whole checklist meets real data and the result is compared with what a person would expect. The next steps follow directly: separate the category sets, require a minimum price history before passing, compare price change with earnings change, and build a labelled set from KRX market alert designations to measure precision and recall instead of judging one company at a time.
