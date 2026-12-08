
import math
import numpy as np
import pandas as pd


class TrajectorySimulator:

    def __init__(self, seed=42):
        self.rng = np.random.default_rng(seed)
        self.seed = seed

    def generate_route(self, distance_m=12000):

        progress = np.linspace(0, distance_m, 500)

        x = progress
        y = 300 * np.sin(progress / 1500)

        altitude = (
            2200
            + progress * 0.12
            + 80 * np.sin(progress / 800)
        )

        return pd.DataFrame({
            "x": x,
            "y": y,
            "altitude_m": altitude
        })

    def simulate_trekker(
        self,
        trekker_id,
        route,
        interval=30
    ):

        x = route["x"].to_numpy()
        y = route["y"].to_numpy()
        altitude = route["altitude_m"].to_numpy()

        segment_lengths = np.hypot(
            np.diff(x), np.diff(y)
        )

        route_distance = np.concatenate([
            [0], np.cumsum(segment_lengths)
        ])

        total_distance = route_distance[-1]

        base_speed = self.rng.uniform(0.7, 1.6)

        progress = 0.0
        timestamp = 0
        elevation_gain = 0.0
        rest_duration = 0
        rest_remaining = 0
        # Simulated common resting locations.
        rest_points = [
            total_distance * 0.25,
            total_distance * 0.50,
            total_distance * 0.75
        ]
        
        visited_rest_points = set()

        previous_altitude = altitude[0]

        records = []

        while True:

            current_x = np.interp(
                progress, route_distance, x
            )

            current_y = np.interp(
                progress, route_distance, y
            )

            current_altitude = np.interp(
                progress, route_distance, altitude
            )

            elevation_gain += max(
                0, current_altitude - previous_altitude
            )

            previous_altitude = current_altitude

            ahead = min(progress + 20, total_distance)

            ahead_altitude = np.interp(
                ahead, route_distance, altitude
            )

            slope = math.degrees(
                math.atan2(
                    ahead_altitude - current_altitude,
                    max(ahead - progress, 1)
                )
            )

            fatigue_factor = max(
                0.55,
                1 - 0.35 * progress / total_distance
            )

            speed = (
                base_speed
                * fatigue_factor
                * math.exp(-0.025 * max(slope, 0))
            )

            speed += self.rng.normal(0, 0.08)
            speed = max(0.2, speed)

            
            if rest_remaining == 0:
            
                # Some trekkers stop at common trail locations.
                for index, rest_point in enumerate(rest_points):
            
                    if (
                        abs(progress - rest_point) <= 35
                        and index not in visited_rest_points
                    ):
            
                        visited_rest_points.add(index)
            
                        if self.rng.random() < 0.85:
            
                            rest_remaining = int(
                                self.rng.integers(6, 20)
                            )
            
                            break
            
                # Occasional independent resting behavior.
                if rest_remaining == 0:
            
                    if self.rng.random() < 0.015:
            
                        rest_remaining = int(
                            self.rng.integers(2, 10)
                        )


            if rest_remaining > 0:
                speed = 0.0
                rest_duration += interval
                rest_remaining -= 1
            else:
                rest_duration = 0

            if progress >= total_distance:
                speed = 0.0

            # Synthetic GPS measurement noise.
            gps_x = current_x + self.rng.normal(0, 5)
            gps_y = current_y + self.rng.normal(0, 5)

            latitude = 30.45 + gps_y / 111320

            longitude = 78.10 + gps_x / (
                111320 * math.cos(math.radians(30.45))
            )

            next_x = np.interp(
                ahead, route_distance, x
            )

            next_y = np.interp(
                ahead, route_distance, y
            )

            heading = math.degrees(
                math.atan2(
                    next_x - current_x,
                    next_y - current_y
                )
            ) % 360

            records.append({
                "session_id": f"NAV-{self.seed}",
                "trekker_id": trekker_id,
                "timestamp": timestamp,
                "latitude": latitude,
                "longitude": longitude,
                "altitude_m": round(current_altitude, 2),
                "speed_mps": round(speed, 3),
                "heading_deg": round(heading, 2),
                "distance_covered_m": round(progress, 2),
                "remaining_distance_m": round(
                    total_distance - progress, 2
                ),
                "elevation_gain_m": round(elevation_gain, 2),
                "slope_deg": round(slope, 2),
                "rest_duration_s": rest_duration,
                "is_resting": int(speed == 0),
                "data_source": "synthetic"
            })

            if progress >= total_distance:
                break

            progress = min(
                total_distance,
                progress + speed * interval
            )

            timestamp += interval

        df = pd.DataFrame(records)

        completion_time = df["timestamp"].iloc[-1]

        df["remaining_time_s"] = (
            completion_time - df["timestamp"]
        )

        return df
