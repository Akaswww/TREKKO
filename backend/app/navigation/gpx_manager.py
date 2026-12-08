
import math
from pathlib import Path

import gpxpy
from pyproj import Geod


class GPXManager:

    def __init__(self):
        self.geod = Geod(ellps="WGS84")

    def load_route(self, file_path):

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        with open(file_path, "r", encoding="utf-8") as file:
            gpx = gpxpy.parse(file)

        segments = []

        for track in gpx.tracks:
            for segment in track.segments:
                if segment.points:
                    segments.append(segment.points)

        if not segments:
            for route in gpx.routes:
                if route.points:
                    segments.append(route.points)

        if len(segments) != 1:
            raise ValueError(
                "Import one continuous route at a time"
            )

        points = segments[0]

        if len(points) < 2:
            raise ValueError("Insufficient route points")

        coordinates = []

        total_distance = 0.0
        elevation_gain = 0.0
        elevation_loss = 0.0

        previous = None

        for point in points:

            lat = float(point.latitude)
            lon = float(point.longitude)

            if not (
                math.isfinite(lat)
                and math.isfinite(lon)
                and -90 <= lat <= 90
                and -180 <= lon <= 180
            ):
                raise ValueError("Invalid GPS coordinates")

            elevation = (
                float(point.elevation)
                if point.elevation is not None
                else None
            )

            if elevation is not None:
                if not math.isfinite(elevation):
                    elevation = None

            if previous is not None:

                _, _, distance = self.geod.inv(
                    previous["longitude"],
                    previous["latitude"],
                    lon,
                    lat
                )

                total_distance += distance

                if (
                    elevation is not None
                    and previous["altitude_m"] is not None
                ):

                    difference = (
                        elevation - previous["altitude_m"]
                    )

                    elevation_gain += max(0, difference)
                    elevation_loss += max(0, -difference)

            record = {
                "latitude": lat,
                "longitude": lon,
                "altitude_m": elevation,
                "distance_covered_m": round(
                    total_distance, 2
                )
            }

            coordinates.append(record)

            previous = record

        elevations = [
            p["altitude_m"]
            for p in coordinates
            if p["altitude_m"] is not None
        ]

        complete_elevation = (
            len(elevations) == len(coordinates)
        )

        return {
            "route_name": gpx.name or file_path.stem,
            "total_points": len(coordinates),
            "total_distance_km": round(
                total_distance / 1000, 3
            ),
            "elevation_gain_m": (
                round(elevation_gain, 2)
                if complete_elevation else None
            ),
            "elevation_loss_m": (
                round(elevation_loss, 2)
                if complete_elevation else None
            ),
            "maximum_altitude_m": (
                max(elevations) if elevations else None
            ),
            "minimum_altitude_m": (
                min(elevations) if elevations else None
            ),
            "complete_elevation_data": complete_elevation,
            "start": coordinates[0],
            "destination": coordinates[-1],
            "coordinates": coordinates
        }

    def to_geojson(self, route):

        return {
            "type": "Feature",
            "properties": {
                "name": route["route_name"],
                "distance_km": route["total_distance_km"]
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [p["longitude"], p["latitude"]]
                    for p in route["coordinates"]
                ]
            }
        }
