import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

import pandas as pd
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


class BaseScraper(ABC):
    """Abstract base for headless real-estate scrapers."""

    def __init__(self, data_dir: str = "data", delay: float = 1.0):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (X11; Linux x86_64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/125.0.0.0 Safari/537.36"
                )
            }
        )

    def fetch_static(self, url: str) -> Optional[str]:
        """Fetch raw HTML with requests."""
        resp = self.session.get(url, timeout=30)
        resp.raise_for_status()
        time.sleep(self.delay)
        return resp.text

    def fetch_dynamic(self, url: str, wait_for: Optional[str] = None) -> Optional[str]:
        """Fetch JS-rendered HTML with Playwright."""
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, wait_until="networkidle")
            if wait_for:
                page.wait_for_selector(wait_for, timeout=10000)
            html = page.content()
            browser.close()
            time.sleep(self.delay)
            return html

    def parse(self, html: str) -> BeautifulSoup:
        return BeautifulSoup(html, "lxml")

    @abstractmethod
    def scrape(self) -> pd.DataFrame:
        """Override in subclass. Must return a DataFrame."""
        ...

    def save_to_parquet(self, df: pd.DataFrame, filename: str) -> Path:
        path = self.data_dir / filename
        df.to_parquet(path, index=False, engine="pyarrow")
        return path
