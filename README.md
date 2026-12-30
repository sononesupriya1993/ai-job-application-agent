# AI Job Application Agent

A personal Python agent that reads my job alert emails, collects every job in one Excel tracker, and uses Claude to score how well each job fits my CV.

I built it because job hunting across LinkedIn, Indeed and Finn.no meant reading many duplicate alert emails and losing track of where I had applied. The agent does the sorting. I still read, decide and apply myself.

## How it works

```
Gmail alerts → parse jobs → fetch descriptions → Excel tracker → Claude scores fit → I review
```

| Step | Script | What it does |
|---|---|---|
| 1 | `fetch_alerts.py` | Logs in to Gmail with **read-only** access (OAuth) and downloads job alert emails from the last 7 days |
| 2 | `test_tracker.py` | Parses each email (`src/job_parser.py`), tries to fetch the full job description (`src/description_fetcher.py`) and adds new jobs to the tracker (`src/tracker.py`) |
| 3 | `score_pending.py` | Scores every job that has no score yet (`src/scorer.py`, Claude API) |
| 4 | `manual_score.py` | For jobs where only the title is known: paste the description by hand to get a real score |
| – | `src/cover_letter.py` | Drafts a two-paragraph cover letter for a chosen job, with a list of banned phrases and an automatic retry if the draft breaks the rules |

## Design decisions

- **Read-only Gmail access.** The agent can read emails but never send, change or delete them.
- **No duplicates.** Each job gets a `job_key` (platform + id or company + title), so running the agent again never adds the same job twice.
- **Honest fallback when a site blocks scripts.** LinkedIn and Indeed hide full descriptions behind a login, and I chose not to work around that. Those jobs are marked *Title only* and get one of three labels instead of a number: *Worth a look*, *Unclear from title* or *Unlikely fit*. Finn.no descriptions are fetched in full.
- **Structured output.** Claude must reply with JSON only (best CV, score 0–100, a one-sentence reason). The code strips code fences and handles replies it cannot parse instead of crashing.
- **No automatic applications.** Applying stays manual, both because of the job sites' terms of use and because every application deserves a human check.

## Checking the AI instead of trusting it

The first version of the scorer counted every listed skill equally, so jobs that were a good fit scored too low when they listed many "nice to have" skills. The updated prompt separates must-haves from nice-to-haves, gives partial credit for close equivalents (for example Tableau for Power BI), and uses clear score bands.

To check whether the change helps, I score a set of real job ads myself and compare my scores with the old and the new version of the scorer.

*Results: in progress.*

## Example tracker row (invented data)

| Platform | Company | Job title | Description | Fit score | Relevance | Why |
|---|---|---|---|---|---|---|
| Finn | Example AS | Dataanalytiker | Full | 72 | | Strong SQL, Python and Power BI match; no experience with dbt |
| LinkedIn | Sample Corp | Data Analyst | Title only | | Worth a look | Title clearly matches the Data Analyst CV |

My real tracker and emails are not in this repository, because they contain personal data.

## Tech stack

Python · Gmail API (OAuth, read-only) · Anthropic Claude API · openpyxl (Excel) · requests and BeautifulSoup · python-dotenv

## Setup

1. Create a virtual environment and install the packages: `pip install -r requirements.txt`
2. Create a Google Cloud project, enable the Gmail API and download `credentials.json` into the project folder.
3. Create a `.env` file with `ANTHROPIC_API_KEY=your-key`.
4. Put your CVs as PDFs in a `cvs/` folder.
5. Run the steps in the table above, in order.

Secrets and personal data (`.env`, `credentials.json`, `token.json`, emails, CVs and the tracker) are excluded by `.gitignore`.

## Status and next steps

- [x] Gmail login, parsing, description fetching, tracker, scoring, cover letter drafts
- [ ] Finish the scorer evaluation (my scores vs old and new prompt)
- [ ] Support LinkedIn's newer alert email format (company and title are currently parsed wrongly for these)
- [ ] `run.py`: run all steps with one command, with logging and a dry-run mode
- [ ] Schedule a daily run

## Author

**Supriya Sonone** · Data Analyst · Oslo, Norway
