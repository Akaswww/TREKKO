"""Planned module: route_deviation. Not implemented yet."""

import math

from shapely.geometry import Point, LineString
from pyproj import CRS, Transformer


class RouteDeviationDetector:

    def __init__(self, route_coordinates):

        if len(route_coordinates) < 2:
            raise ValueError(
                "Route requires at least two coordinates"
            )

        center_lat = sum(
            p[0] for p in route_coordinates
        ) / len(route_coordinates)

        center_lon = sum(
            p[1] for p in route_coordinates
        ) / len(route_coordinates)

        # Local metric projection.
        local_crs = CRS.from_proj4(
            f"+proj=aeqd "
            f"+lat_0={center_lat} "
            f"+lon_0={center_lon} "
            "+datum=WGS84 +units=m +no_defs"
        )

        self.transformer = Transformer.from_crs(
            "EPSG:4326",
            local_crs,
            always_xy=True
        )

        self.inverse_transformer = Transformer.from_crs(
            local_crs,
            "EPSG:4326",
            always_xy=True
        )

        projected_route = [

            self.transformer.transform(lon, lat)

            for lat, lon in route_coordinates
        ]

        self.route = LineString(projected_route)

        if self.route.length == 0:
            raise ValueError("Invalid route geometry")

    def detect(self, latitude, longitude):

        if not (
            math.isfinite(latitude)
            and math.isfinite(longitude)
        ):
            raise ValueError("Invalid GPS coordinates")

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude")

        x, y = self.transformer.transform(
            longitude,
            latitude
        )

        point = Point(x, y)

        deviation = point.distance(
            self.route
        )

        nearest_distance = self.route.project(
            point
        )

        nearest_point = self.route.interpolate(
            nearest_distance
        )

        nearest_lon, nearest_lat = (
            self.inverse_transformer.transform(
                nearest_point.x,
                nearest_point.y
            )
        )

        if deviation <= 30:

            status = "ON_TRAIL"
            action = "Continue monitoring"

        elif deviation <= 75:

            status = "CAUTION"
            action = "Check planned route"

        elif deviation <= 150:

            status = "OFF_TRAIL"
            action = "Review location and surroundings"

        else:

            status = "HIGH_DEVIATION"
            action = "Notify trek leader and assess location"

        return {
            "latitude": latitude,
            "longitude": longitude,

            "deviation_m": round(deviation, 2),

            "status": status,

            "nearest_trail_latitude": nearest_lat,

            "nearest_trail_longitude": nearest_lon,

            "estimated_route_progress_percent": round(
                nearest_distance / self.route.length * 100,
                2
            ),

            "recommended_action": action
        }
