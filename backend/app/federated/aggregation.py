
import numpy as np

from flwr.server.strategy.aggregate import aggregate


def federated_average(client_updates):

    if not client_updates:

        raise ValueError(
            "No client updates received"
        )

    total_samples = sum(
        samples
        for _, samples in client_updates
    )

    if total_samples <= 0:

        raise ValueError(
            "Invalid training sample count"
        )

    # Flower's weighted FedAvg implementation.
    averaged_parameters = aggregate(
        client_updates
    )

    return averaged_parameters


def calculate_parameter_bytes(parameters):

    return sum(
        np.asarray(parameter).nbytes
        for parameter in parameters
    )
