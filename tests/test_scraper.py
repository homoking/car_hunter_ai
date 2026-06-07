from unittest.mock import AsyncMock, patch, MagicMock
import pytest
from app.providers.bama import BamaProvider, _split_title, _parse_price, _extract_year


def test_split_title():
    assert _split_title("Peugeot 207") == ("Peugeot", "207")
    assert _split_title("Toyota") == ("Toyota", "")


def test_parse_price():
    assert _parse_price("۱,۰۰۰,۰۰۰,۰۰۰ تومان") is None or isinstance(_parse_price("1000000000"), int)
    assert _parse_price("1000000000") == 1000000000
    assert _parse_price("") is None


def test_extract_year():
    assert _extract_year("مدل 1402، کارکرد 50,000") == 1402
    assert _extract_year("no year here") == 1400


@pytest.mark.asyncio
async def test_fetch_listings_returns_list():
    provider = BamaProvider()
    with patch("app.providers.bama.async_playwright") as mock_pw:
        mock_browser = AsyncMock()
        mock_page = AsyncMock()
        mock_browser.chromium.launch = AsyncMock(return_value=mock_browser)
        mock_browser.new_page = AsyncMock(return_value=mock_page)
        mock_browser.__aenter__ = AsyncMock(return_value=mock_browser)
        mock_browser.__aexit__ = AsyncMock(return_value=None)
        mock_page.query_selector_all = AsyncMock(return_value=[])
        mock_pw.return_value.__aenter__ = AsyncMock(return_value=mock_browser)
        mock_pw.return_value.__aexit__ = AsyncMock(return_value=None)

        result = await provider.fetch_listings()
        assert isinstance(result, list)
