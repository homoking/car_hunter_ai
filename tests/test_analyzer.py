from app.models.vehicle import Vehicle
from app.services.analyzer_service import calculate_market_averages, detect_opportunities
from app.models.market_average import MarketAverage
from app.models.alert import Alert, AlertType


def _make_vehicle(db, price, brand="Peugeot", model="207", year=1402, suffix=""):
    v = Vehicle(
        source="bama",
        source_listing_id=f"test-{price}{suffix}",
        brand=brand,
        model=model,
        year=year,
        price=price,
        url=f"https://example.com/{price}{suffix}",
    )
    db.add(v)
    db.flush()
    return v


def test_calculate_market_averages(db):
    _make_vehicle(db, 1_000_000_000, suffix="a")
    _make_vehicle(db, 1_200_000_000, suffix="b")
    db.commit()

    calculate_market_averages(db)
    avg = db.query(MarketAverage).filter_by(brand="Peugeot", model="207", year=1402).first()
    assert avg is not None
    assert avg.average_price == 1_100_000_000
    assert avg.listing_count == 2


def test_detect_opportunities(db):
    # Market average is 1B; undervalued threshold is 0.9 → 900M
    _make_vehicle(db, 850_000_000, suffix="c")
    db.commit()

    calculate_market_averages(db)
    count = detect_opportunities(db)
    assert count >= 1
    alert = db.query(Alert).filter_by(alert_type=AlertType.UNDERVALUED).first()
    assert alert is not None
