
import numpy as np


def make_serializable(value):

    if isinstance(value, np.ndarray):

        return make_serializable(value.tolist())

    if isinstance(value, np.generic):

        return make_serializable(value.item())

    if isinstance(value, dict):

        return {
            key: make_serializable(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):

        return [
            make_serializable(item)
            for item in value
        ]

    if isinstance(value, float):

        if not np.isfinite(value):
            return None

    return value
