
import os
import pytest
from datetime import datetime, timezone

from app.database import SessionLocal, engine
from app.models import City, AQIReading
from app.waqi_storage import save_waqi_payload


@pytest.fixture
def db():
    assert os.getenv("GITHUB_ACTIONS") == "true"
    assert engine.dialect.name == "postgresql"
    assert engine.url.database == "aqms_ci"

    with SessionLocal() as session:
        yield session


def sample_payload(
    date="2024-06-01T12:00:00+05:00",
    aqi=145
):
    return {
        "status": "ok",
        "data": {
            "aqi": aqi,
            "time": {"iso": date},
            "iaqi": {
                "pm25": {"v": 90},
                "pm10": {"v": 70},
                "no2": {"v": 15},
                "co": {"v": 5}
            }
        }
    }


# Test 1: Store WAQI observation
def test_save_waqi(db):

    result = save_waqi_payload(
        db, "Lahore", sample_payload()
    )

    assert result["status"] == "saved"
    assert result["source"] == "WAQI"

    reading = db.get(
        AQIReading, result["reading_id"]
    )

    assert reading.aqi == 145
    assert reading.pm25 == 90
    assert reading.pm10 == 70
    assert reading.no2 == 15
    assert reading.co == 5
    assert reading.source == "WAQI"

    assert reading.recorded_at.astimezone(
        timezone.utc
    ) == datetime(
        2024, 6, 1, 7, 0, tzinfo=timezone.utc
    )


# Test 2: Prevent duplicate observations
def test_duplicate_waqi(db):

    payload = sample_payload(
        date="2024-06-02T12:00:00+05:00"
    )

    first = save_waqi_payload(
        db, "Lahore", payload
    )

    second = save_waqi_payload(
        db, "Lahore", payload
    )

    assert first["status"] == "saved"
    assert second["status"] == "duplicate"

    assert (
        first["reading_id"] ==
        second["reading_id"]
    )


# Test 3: Handle missing pollutant values
def test_missing_pollutants(db):

    payload = {
        "status": "ok",
        "data": {
            "aqi": 73,
            "time": {
                "iso": "2024-06-03T12:00:00+05:00"
            },
            "iaqi": {
                "pm25": {"v": 29}
            }
        }
    }

    result = save_waqi_payload(
        db, "Lahore", payload
    )

    reading = db.get(
        AQIReading, result["reading_id"]
    )

    assert reading.pm25 == 29
    assert reading.pm10 is None
    assert reading.no2 is None
    assert reading.co is None


# Test 4: Reject invalid WAQI responses
def test_invalid_waqi(db):

    invalid = [
        {"status": "error"},
        sample_payload(aqi=-10),
        sample_payload(aqi="invalid"),
        sample_payload(
            date="2024-06-04T12:00:00"
        ),
        sample_payload(date="not-a-date")
    ]

    for payload in invalid:

        with pytest.raises(ValueError):
            save_waqi_payload(
                db, "Lahore", payload
            )


# Test 5: Reject unknown cities
def test_unknown_city(db):

    with pytest.raises(
        ValueError, match="City not found"
    ):
        save_waqi_payload(
            db,
            "Unknown City",
            sample_payload(
                date="2024-06-05T12:00:00+05:00"
            )
        )
