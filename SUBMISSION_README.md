# Associate Solutions Engineer — Assessment Package

**Note:** The repo originally had no CSVs in the workspace, so `customers.csv` and `plans.csv` here are **sample datasets** whose headers match `task2.sql`. If your official assessment files use different column names, update the SQL (or rename columns on import) to match exactly.

## What’s included

| File | Purpose |
|------|---------|
| `task1.py` | Asia + population filter, exchange rates, terminal table + `output.csv` |
| `task2.sql` | Three labeled queries aligned to CSV column names |
| `task3.md` | Prospect reply (subject + body + talking points) |
| `customers.csv`, `plans.csv` | Sample data matching `task2.sql` (see note below) |
| `requirements.txt` | `requests` for Task 1 |

## Task 1 — Run

1. Sign up at [Open Exchange Rates](https://openexchangerates.org/) and copy your **App ID**.
2. In `task1.py`, set `API_KEY = "YOUR_ACTUAL_APP_ID"`.
3. Install and run:

```bash
pip install -r requirements.txt
python task1.py
```

**Outputs:** formatted table in the terminal and `output.csv` in the current working directory.

**Assumptions**

- REST Countries v3.1 Asia endpoint returns list payloads; missing `capital` / `currencies` are handled without crashing.
- Open Exchange Rates returns USD-based `rates`; for each country currency we show that API’s numeric rate, or **Unavailable** if the code is missing from `rates`. USD is shown as `1.0`.

## Task 2 — CSV schema

Queries assume tables `customers` and `plans` imported from the CSVs with **these headers**:

- **customers:** `company_name`, `plan`, `api_calls_this_month`, `api_calls_last_month`, `last_active_date`
- **plans:** `plan`, `monthly_api_limit`

**If your official assessment CSVs use different column names**, rename columns in the import step or adjust the SQL to match—do not guess in an interview; say you aligned queries to the provided schema.

**Date logic:** “Today” is **2024-03-11**. “Active in the last 30 days” is implemented as `last_active_date >= 2024-02-10` (inclusive cutoff).

## Task 3

Copy the subject and body from `task3.md` into your email client; replace bracketed placeholders.

---

## Task 1 — How the script works (short)

1. **GET** REST Countries `…/region/asia` and validate the payload is a list.  
2. **Filter** to `population > 50_000_000` using safe numeric parsing.  
3. **Normalize** display fields (common name, first capital, primary ISO currency code).  
4. **GET** Open Exchange Rates `latest.json` with `app_id`, read the `rates` map.  
5. For each country, **resolve** the rate for its currency (or **Unavailable**); USD is shown as `1.0`.  
6. **Print** a fixed-width table to stdout and **write** the same data to `output.csv`.  
7. **Errors:** `requests` failures and unexpected JSON shape are caught; message states which integration failed; **exit code 1**.

## Task 1 — Interview talking points (4–6)

1. **Separation of concerns:** network fetch, domain filtering, formatting, and CSV export are isolated for testing and readability.  
2. **Defensive parsing:** optional API fields (`capital`, `currencies`, `population`) won’t crash the script.  
3. **Exchange-rate gaps:** missing currencies in OER are explicit **Unavailable**, not exceptions.  
4. **Operational clarity:** timeouts, `raise_for_status`, and distinct error messages per API make failures diagnosable in a log.  
5. **USD-base semantics:** OER quotes foreign units per 1 USD; the script documents that choice so numbers aren’t misread as “USD per foreign unit.”  
6. **No extra UI deps:** ASCII table keeps the solution portable and interview-friendly without pulling in formatting libraries.

## Task 2 — What each query does (short)

- **Query A:** Enterprise-only slice, **activity window** ending on 2024-03-11 (inclusive floor **2024-02-10**), sorted by volume—good for CSM / success outreach.  
- **Query B:** Month-over-month **percent change** with **CASE** guard so last month = 0 does not divide by zero (returns NULL for that case).  
- **Query C:** **Inner join** on plan key, surfaces **overage** (usage > published limit) for billing or upsell conversations.

## Task 2 — Interview talking points (3–5)

1. **Explicit “as-of” date** avoids ambiguous “this month” in SQL interviews.  
2. **Portable predicates** (`>= '2024-02-10'`) over dialect-specific `INTERVAL` where possible.  
3. **NULL vs zero** for % change when the prior period had no calls—signals “not computable” instead of inventing infinity.  
4. **Join key** (`plan`) is documented; I’d confirm in a real job that plan names are stable 1:1 with the plans table or switch to `plan_id`.  
5. **Readable projections** (aliases like `actual_calls_this_month`) make results self-explanatory for non-SQL stakeholders.

---

## Loom walkthrough script (~3–5 minutes)

**[0:00–0:30] Intro**  
“Hi, I’m walking through three parts of the assessment: a small Python integration with two APIs, SQL analytics on customer and plan usage, and a customer email for a prospect scenario.”

**[0:30–1:45] Task 1**  
“`task1.py` pulls all Asian countries from REST Countries, filters to population over 50 million, and normalizes fields defensively—name, capital, population, and primary currency. Then it calls Open Exchange Rates with my app ID, builds a map of currency codes to rates, and for each country either prints the USD-base rate from the API or marks it Unavailable if the code isn’t in the response. I print an aligned ASCII table for readability and write the same rows to `output.csv`. Errors are grouped by which API failed, using `raise_for_status` and clear stderr messages before exiting non-zero.”

**[1:45–3:15] Task 2**  
“For SQL, I treated the CSVs as `customers` and `plans`. Query A is Enterprise customers active since February 10th relative to March 11th as ‘today,’ ordered by this month’s API calls. Query B compares this month to last month with a CASE to avoid divide-by-zero—when last month is zero, percent change is NULL rather than blowing up. Query C joins on plan name and surfaces overages where actual calls exceed the plan limit. I kept date cutoffs as literals so the logic is obvious in a review.”

**[3:15–4:30] Task 3**  
“The email thanks Sanjay, explains the overnight 500s as timeout during a long migration, confirms no data loss, and gives practical guidance on retries. I’m explicit that manual orders can’t be merged via API but offer a reconciliation conversation. I share the tracking docs placeholder and set a careful expectation on ETA—not in the response today, on the Q3 roadmap without over-committing.”

**[4:30–5:00] Close**  
“I prioritized correctness, readable structure, and customer-safe communication. Happy to dive deeper into any part.”
