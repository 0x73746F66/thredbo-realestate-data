import re
from datetime import datetime
from typing import List

import pandas as pd

from .base_scraper import BaseScraper


class ThredboAgencyScraper(BaseScraper):
    """
    Scraper for Thredbo NSW real-estate listings.

    Targets:
    - Thredbo Real Estate (thredbo.com.au/real-estate)
    - Ray White Jindabyne / Thredbo pages
    - LJ Hooker Jindabyne
    - Domain / Realestate.com.au filtered to Thredbo 2625
    """

    SOURCES = {
        "thredbo_com_au": "https://www.thredbo.com.au/real-estate/",
        "ray_white_jindabyne": (
            "https://www.raywhite.com/agencies/jindabyne/"
            "?category=residential&suburb=thredbo-nsw-2625"
        ),
        "lj_hooker_jindabyne": (
            "https://www.ljhooker.com.au/agencies/nsw/snowy-monaro-region/"
            "jindabyne?searchtype=for-sale&suburb=Thredbo,%20NSW%202625"
        ),
    }

    def scrape_thredbo_com_au(self) -> pd.DataFrame:
        """Scrape the official Thredbo real-estate page."""
        url = self.SOURCES["thredbo_com_au"]
        html = self.fetch_dynamic(url, wait_for="article, .property, .listing")
        soup = self.parse(html)

        listings: List[dict] = []
        # Generic selectors — adjust after inspecting live DOM
        for card in soup.select(".property-card, .listing-card, article"):
            title = card.select_one(".title, h2, h3")
            price = card.select_one(".price, .property-price")
            link = card.select_one("a")
            listings.append(
                {
                    "source": "thredbo.com.au",
                    "title": title.get_text(strip=True) if title else None,
                    "price_text": price.get_text(strip=True) if price else None,
                    "url": link["href"] if link and link.has_attr("href") else None,
                    "scraped_at": datetime.utcnow().isoformat(),
                }
            )
        return pd.DataFrame(listings)

    def scrape_ray_white(self) -> pd.DataFrame:
        """Scrape Ray White Jindabyne Thredbo listings."""
        url = self.SOURCES["ray_white_jindabyne"]
        html = self.fetch_dynamic(url, wait_for=".property-card")
        soup = self.parse(html)

        listings: List[dict] = []
        for card in soup.select(".property-card"):
            title = card.select_one(".property-card__title")
            price = card.select_one(".property-card__price")
            beds = card.select_one(".property-card__bedrooms")
            baths = card.select_one(".property-card__bathrooms")
            link = card.select_one("a")
            listings.append(
                {
                    "source": "raywhite.com",
                    "title": title.get_text(strip=True) if title else None,
                    "price_text": price.get_text(strip=True) if price else None,
                    "bedrooms": self._extract_int(beds),
                    "bathrooms": self._extract_int(baths),
                    "url": (
                        "https://www.raywhite.com" + link["href"]
                        if link and link.has_attr("href") and link["href"].startswith("/")
                        else link["href"] if link and link.has_attr("href") else None
                    ),
                    "scraped_at": datetime.utcnow().isoformat(),
                }
            )
        return pd.DataFrame(listings)

    def scrape_lj_hooker(self) -> pd.DataFrame:
        """Scrape LJ Hooker Jindabyne Thredbo listings."""
        url = self.SOURCES["lj_hooker_jindabyne"]
        html = self.fetch_dynamic(url, wait_for=".listing-item")
        soup = self.parse(html)

        listings: List[dict] = []
        for card in soup.select(".listing-item"):
            title = card.select_one(".listing-title")
            price = card.select_one(".listing-price")
            link = card.select_one("a")
            listings.append(
                {
                    "source": "ljhooker.com.au",
                    "title": title.get_text(strip=True) if title else None,
                    "price_text": price.get_text(strip=True) if price else None,
                    "url": link["href"] if link and link.has_attr("href") else None,
                    "scraped_at": datetime.utcnow().isoformat(),
                }
            )
        return pd.DataFrame(listings)

    def scrape(self) -> pd.DataFrame:
        """Run all agency scrapers and concatenate."""
        frames = []
        for method in (self.scrape_thredbo_com_au, self.scrape_ray_white, self.scrape_lj_hooker):
            try:
                df = method()
                if not df.empty:
                    frames.append(df)
            except Exception as exc:
                print(f"Scraper {method.__name__} failed: {exc}")
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    @staticmethod
    def _extract_int(tag) -> Optional[int]:
        if not tag:
            return None
        match = re.search(r"\d+", tag.get_text(strip=True))
        return int(match.group()) if match else None
