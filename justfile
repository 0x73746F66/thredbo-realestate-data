set dotenv-load

# Default recipe — show available commands
default:
    @just --list

# Sync dependencies with uv
sync:
    uv sync

# Install Playwright browsers
install-browsers:
    uv run playwright install chromium

# Run the Thredbo scraper
scrape:
    uv run python -c "
    from src.scrapers import ThredboAgencyScraper
    scraper = ThredboAgencyScraper()
    df = scraper.scrape()
    scraper.save_to_parquet(df, 'thredbo_listings.parquet')
    print(df.head())
    "

# Start Jupyter notebook server
notebook:
    uv run jupyter notebook notebooks/

# Format code with ruff
fmt:
    uv run ruff format src/

# Lint code with ruff
lint:
    uv run ruff check src/

# Run tests
 test:
    uv run pytest

# Clean generated artifacts
clean:
    rm -rf data/*.parquet
    find src -type d -name __pycache__ -exec rm -rf {} +
    find src -type f -name '*.pyc' -delete
