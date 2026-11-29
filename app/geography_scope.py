
from sqlalchemy.orm import Session
from app.models import User, City, Region


def get_accessible_cities(db: Session, user_id):

    user = db.get(User, user_id)

    if user is None:
        raise ValueError("User not found")

    if not user.is_active:
        raise PermissionError("Inactive account")

    role = user.role.strip().lower()

    query = db.query(City).join(
        Region, City.region_id == Region.id
    )

    if role in ("citizen", "super_admin"):
        pass

    elif role == "provincial_officer":

        if user.province_id is None:
            raise PermissionError(
                "Province not assigned"
            )

        query = query.filter(
            Region.province_id == user.province_id
        )

    elif role == "regional_officer":

        if user.region_id is None:
            raise PermissionError(
                "Region not assigned"
            )

        query = query.filter(
            Region.id == user.region_id
        )

        if user.province_id is not None:
            query = query.filter(
                Region.province_id == user.province_id
            )

    else:
        raise PermissionError("Invalid role")

    cities = query.order_by(City.name).all()

    return [
        {
            "id": city.id,
            "name": city.name,
            "region_id": city.region_id,
            "latitude": city.latitude,
            "longitude": city.longitude
        }
        for city in cities
    ]
