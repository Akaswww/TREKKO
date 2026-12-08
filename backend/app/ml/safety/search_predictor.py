"""Planned module: search_predictor. Not implemented yet."""

import numpy as np

from pyproj import CRS, Transformer
from shapely.geometry import LineString, Point


class MissingTrekkerPredictor:

    def __init__(self, num_particles=5000, seed=42):

        if num_particles < 100:
            raise ValueError("Use at least 100 particles")

        self.num_particles = num_particles
        self.rng = np.random.default_rng(seed)

    def predict(
        self,
        latitude,
        longitude,
        speed_mps,
        heading_deg,
        elapsed_seconds,
        route_coordinates=None
    ):

        if not -90 <= latitude <= 90:
            raise ValueError("Invalid latitude")

        if not -180 <= longitude <= 180:
            raise ValueError("Invalid longitude")

        if not 0 <= elapsed_seconds <= 21600:
            raise ValueError(
                "Prototype supports up to six hours"
            )

        if not 0 <= speed_mps <= 3.5:
            raise ValueError("Invalid walking speed")

        local_crs = CRS.from_proj4(
            f"+proj=aeqd "
            f"+lat_0={latitude} "
            f"+lon_0={longitude} "
            "+datum=WGS84 +units=m +no_defs"
        )

        forward = Transformer.from_crs(
            "EPSG:4326",
            local_crs,
            always_xy=True
        )

        inverse = Transformer.from_crs(
            local_crs,
            "EPSG:4326",
            always_xy=True
        )

        n = self.num_particles

        # Initial GPS uncertainty.
        x = self.rng.normal(0, 5, n)
        y = self.rng.normal(0, 5, n)

        speeds = np.clip(
            self.rng.normal(
                speed_mps, 0.3, n
            ),
            0, 2.5
        )

        headings = np.radians(
            self.rng.normal(
                heading_deg, 25, n
            )
        )

        # Assumed movement scenarios.
        modes = self.rng.choice(
            ["moving", "stopped", "wandering"],
            size=n,
            p=[0.65, 0.20, 0.15]
        )

        speeds[modes == "stopped"] = 0

        wandering = modes == "wandering"

        headings[wandering] = self.rng.uniform(
            0, 2 * np.pi,
            wandering.sum()
        )

        remaining = elapsed_seconds

        while remaining > 0:

            dt = min(30, remaining)

            moving = modes != "stopped"

            headings[moving] += self.rng.normal(
                0,
                np.radians(8) * np.sqrt(dt / 30),
                moving.sum()
            )

            x[moving] += (
                speeds[moving]
                * np.sin(headings[moving])
                * dt
            )

            y[moving] += (
                speeds[moving]
                * np.cos(headings[moving])
                * dt
            )

            remaining -= dt

        weights = np.ones(n, dtype=float)

        if route_coordinates is not None:

            if len(route_coordinates) < 2:
                raise ValueError(
                    "Route needs at least two points"
                )

            route = LineString([
                forward.transform(lon, lat)
                for lat, lon in route_coordinates
            ])

            distances = np.array([
                Point(px, py).distance(route)
                for px, py in zip(x, y)
            ])

            # Prefer locations near the known trail,
            # without excluding off-trail possibilities.
            weights = (
                0.25
                + 0.75 * np.exp(
                    -distances / 150
                )
            )

        weights /= weights.sum()

        lon, lat = inverse.transform(x, y)

        radial_distances = np.hypot(x, y)

        order = np.argsort(radial_distances)

        cumulative = np.cumsum(weights[order])

        index = np.searchsorted(cumulative, 0.95)

        index = min(index, n - 1)

        radius_95 = float(
            radial_distances[order[index]]
        )

        return {
            "last_known_latitude": latitude,
            "last_known_longitude": longitude,
            "elapsed_minutes": elapsed_seconds / 60,
            "particle_count": n,
            "simulated_95_percent_radius_m": round(
                radius_95, 2
            ),
            "particles": {
                "latitude": lat.tolist(),
                "longitude": lon.tolist(),
                "x": x.tolist(),
                "y": y.tolist(),
                "weight": weights.tolist()
            },
            "method": "particle_motion_prediction",
            "data_source": "simulated_motion",
            "advisory_only": True
        }
