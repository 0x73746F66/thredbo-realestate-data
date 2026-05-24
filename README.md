# Thredbo Real Estate Data

Python notebooks and headless scrapers for collecting property and land listings in **Thredbo, NSW 2625**.

## What's inside

- `src/scrapers/` — BeautifulSoup + Playwright scrapers for local agencies
- `notebooks/` — Jupyter notebooks for exploration and analysis
- `data/` — Parquet flat files (gitignored, created at runtime)

## Setup

Uses [`uv`](https://docs.astral.sh/uv/) for dependency and environment management, and [`just`](https://github.com/casey/just) for task running.

```bash
uv sync
just install-browsers
```

Or install in your own venv:

```bash
uv pip install -e .
playwright install chromium
```

## Usage

Run scrapers:

```bash
just scrape
```

Open notebooks:

```bash
just notebook
```

Other tasks:

```bash
just fmt      # format with ruff
just lint     # lint with ruff
just test     # run pytest
just clean    # remove generated artifacts
```

## Data schema

| Column      | Type   | Description                          |
|-------------|--------|--------------------------------------|
| source      | str    | Agency or portal name                |
| title       | str    | Property title / address             |
| price_text  | str    | Raw price string (e.g. "$1,200,000") |
| bedrooms    | int    | Bedroom count (if available)         |
| bathrooms   | int    | Bathroom count (if available)        |
| url         | str    | Link to listing                      |
| scraped_at  | str    | ISO timestamp of scrape              |

## Ethical scraping

- Respect `robots.txt`
- Keep `delay >= 1.0` seconds between requests
- Do not hammer servers — run scrapers sparingly

## Sources

- [thredbo.com.au/real-estate](https://www.thredbo.com.au/real-estate/)
- Ray White Jindabyne
- LJ Hooker Jindabyne
