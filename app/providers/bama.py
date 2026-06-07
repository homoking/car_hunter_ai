import logging
import re
from playwright.async_api import async_playwright
from app.providers.base import BaseProvider
from app.schemas.vehicle import VehicleCreate

logger = logging.getLogger(__name__)

BASE_URL = "https://bama.ir/car/all-brands/all-models/all-trims?hasprice=true&page={page}"
MAX_PAGES = 5  # هر بار 5 صفحه اول رو می‌خونه (قابل تنظیم)


class BamaProvider(BaseProvider):
    async def fetch_listings(self) -> list[VehicleCreate]:
        vehicles: list[VehicleCreate] = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            try:
                page = await browser.new_page()
                # User-Agent واقعی تا bot detection نخوره
                await page.set_extra_http_headers({
                    "User-Agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/124.0.0.0 Safari/537.36"
                    )
                })

                for page_num in range(1, MAX_PAGES + 1):
                    url = BASE_URL.format(page=page_num)
                    logger.info("Scraping Bama page %d: %s", page_num, url)
                    try:
                        await page.goto(url, timeout=30_000, wait_until="domcontentloaded")
                        # منتظر لود شدن لیست آگهی‌ها
                        await page.wait_for_selector("li.bama-ad", timeout=15_000)
                    except Exception as e:
                        logger.warning("Page %d failed to load: %s", page_num, e)
                        break

                    cards = await page.query_selector_all("li.bama-ad")
                    if not cards:
                        logger.info("No more listings on page %d, stopping.", page_num)
                        break

                    for card in cards:
                        try:
                            vehicle = await self._parse_card(card)
                            if vehicle:
                                vehicles.append(vehicle)
                        except Exception as exc:
                            logger.warning("Failed to parse card: %s", exc)

            finally:
                await browser.close()

        logger.info("Fetched %d listings from Bama", len(vehicles))
        return vehicles

    async def _parse_card(self, card) -> VehicleCreate | None:
        """
        ساختار HTML باما (بر اساس scraper های موجود):

        <li class="bama-ad ...">
          <h2 itemprop="name">پژو 207، دنده‌ای</h2>       ← عنوان
          <span class="year-label ...">۱۴۰۲</span>        ← سال
          <p class="price hidden-xs">۵۰,۰۰۰ کیلومتر</p>   ← کارکرد
          <span itemprop="cost">۸۵۰,۰۰۰,۰۰۰</span>       ← قیمت
          <a href="/car/peugeot-207/...">...</a>           ← لینک
        </li>
        """
        # عنوان (برند و مدل)
        title_el = await card.query_selector("h2[itemprop='name']")
        if not title_el:
            return None
        title = (await title_el.inner_text()).strip()

        # لینک
        link_el = await card.query_selector("a[href*='/car/']")
        href = (await link_el.get_attribute("href") or "") if link_el else ""

        # قیمت
        price_el = await card.query_selector("span[itemprop='cost']")
        price_text = (await price_el.inner_text()).strip() if price_el else ""

        # سال
        year_el = await card.query_selector(".year-label")
        year_text = (await year_el.inner_text()).strip() if year_el else ""

        # کارکرد
        mileage_el = await card.query_selector(".price.hidden-xs")
        mileage_text = (await mileage_el.inner_text()).strip() if mileage_el else ""

        # شهر (اگه وجود داشت)
        city_el = await card.query_selector(".location-label, .city-label, [class*='city']")
        city = (await city_el.inner_text()).strip() if city_el else None

        # پارس کردن داده‌ها
        brand, model, gearbox = _parse_title(title)
        year = _extract_persian_number(year_text) or 1400
        price = _extract_persian_number(price_text)
        mileage = _extract_persian_number(mileage_text)
        listing_id = _extract_listing_id(href) or href[-20:]

        if not brand:
            return None

        return VehicleCreate(
            source="bama",
            source_listing_id=listing_id,
            brand=brand,
            model=model,
            year=year,
            mileage=mileage,
            gearbox=gearbox,
            city=city,
            price=price,
            url=f"https://bama.ir{href}" if href.startswith("/") else href,
        )


# ── helper functions ──────────────────────────────────────────────────────────

def _parse_title(title: str) -> tuple[str, str, str | None]:
    """
    نمونه عنوان‌های باما:
      'پژو 207، دنده‌ای'
      'سمند LX، دوگانه‌سوز'
      'تویوتا کمری'
    """
    gearbox = None
    parts = title.split("،")
    car_part = parts[0].strip()
    if len(parts) > 1:
        gearbox = parts[1].strip()

    # اولین کلمه = برند، بقیه = مدل
    words = car_part.split(maxsplit=1)
    brand = words[0] if words else car_part
    model = words[1] if len(words) > 1 else ""
    return brand, model, gearbox


def _extract_persian_number(text: str) -> int | None:
    """
    اعداد فارسی/عربی و انگلیسی رو به int تبدیل می‌کنه.
    مثال: '۸۵۰,۰۰۰,۰۰۰' → 850000000
    """
    # تبدیل اعداد فارسی به انگلیسی
    persian_map = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    normalized = text.translate(persian_map)
    digits = re.sub(r"[^\d]", "", normalized)
    return int(digits) if digits else None


def _extract_listing_id(href: str) -> str | None:
    """
    از URL لینک باما، ID آگهی رو استخراج می‌کنه.
    مثال: /car/peugeot-207/ab12345 → ab12345
    """
    if not href:
        return None
    parts = [p for p in href.rstrip("/").split("/") if p]
    return parts[-1] if parts else None
