
import os
from datetime import datetime, timedelta, timezone

import pytest

from app.database import SessionLocal, engine
from app.models import City, AQIReading
from app.cache_fallback import get_cached_aqi


@pytest.fixture
def db():
    assert os.getenv("GITHUB_ACTIONS") == "true"
    assert engine.dialect.name == "postgresql"
    assert engine.url.database == "aqms_ci"

    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


def add_reading(db, hours_ago, aqi, source="WAQI"):
    city = db.query(City).filter_by(name="Lahore").one()

    reading = AQIReading(
        city_id=city.id,
        aqi=aqi,
        recorded_at=datetime.now(timezone.utc)
        - timedelta(hours=hours_ago),
        source=source,
        pm25=45,
        pm10=70
    )

    db.add(reading)
    db.flush()


def test_no_cached_data(db):
    result = get_cached_aqi(db, "Lahore")

    assert result["status"] == "unavailable"
    assert result["aqi"] is None
    assert result["is_cached"] is False


def test_recent_cached_data(db):
    add_reading(db, 0.25, 115)

    result = get_cached_aqi(db, "Lahore")

    assert result["aqi"] == 115
    assert result["status"] == "cached"
    assert result["is_cached"] is True
    assert result["is_stale"] is False
    assert result["recorded_at"] is not None
    assert result["source"] == "WAQI"


def test_old_cached_data(db):
    add_reading(db, 8, 175)

    result = get_cached_aqi(db, "Lahore")

    assert result["aqi"] == 175
    assert result["is_cached"] is True
    assert result["is_stale"] is True
    assert result["age_hours"] >= 8


def test_ignore_other_sources_and_future_data(db):
    add_reading(db, 5, 120, "WAQI")
    add_reading(db, 0.1, 250, "THIRD_PARTY_TEST")
    add_reading(db, -2, 300, "WAQI")

    result = get_cached_aqi(db, "Lahore")

    assert result["aqi"] == 120
    assert result["source"] == "WAQI"
    assert result["is_stale"] is True


def test_invalid_inputs(db):
    with pytest.raises(ValueError, match="City not found"):
        get_cached_aqi(db, "Unknown City")

    with pytest.raises(
        ValueError,
        match="Stale threshold must be positive"
    ):
        get_cached_aqi(db, "Lahore", 0)
