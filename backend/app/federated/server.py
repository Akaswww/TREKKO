"""Planned module: server. Not implemented yet."""

import torch

from .model import TrekkoLinkModel

from .client import (
    TrekkoFederatedClient,
    get_model_parameters,
    set_model_parameters
)

from .aggregation import (
    federated_average,
    calculate_parameter_bytes
)

from .evaluation import evaluate_model


class TrekkoFederatedServer:

    def __init__(
        self,
        client_data,
        validation_data,
        rounds=10,
        local_epochs=2
    ):

        torch.manual_seed(42)

        self.global_model = TrekkoLinkModel(
            input_size=10
        )

        self.clients = [

            TrekkoFederatedClient(
                client_id,
                data["X"],
                data["y"]
            )

            for client_id, data
            in client_data.items()
        ]

        self.X_val, self.y_val = validation_data

        self.rounds = rounds
        self.local_epochs = local_epochs

        self.history = []

        self.total_communication_bytes = 0

    def train(self):

        parameters = get_model_parameters(
            self.global_model
        )

        model_bytes = calculate_parameter_bytes(
            parameters
        )

        print("Total clients:", len(self.clients))
        print("Model payload bytes:", model_bytes)

        for round_id in range(1, self.rounds + 1):

            updates = []

            weighted_loss = 0.0
            total_samples = 0

            for index, client in enumerate(
                self.clients
            ):

                updated, samples, metrics = client.fit(
                    parameters,
                    {
                        "local_epochs": self.local_epochs,
                        "seed": 42 + round_id * 100 + index
                    }
                )

                updates.append(
                    (updated, samples)
                )

                weighted_loss += (
                    metrics["training_loss"] * samples
                )

                total_samples += samples

                # Estimate model download + upload payload.
                self.total_communication_bytes += (
                    model_bytes
                    + calculate_parameter_bytes(updated)
                )

            parameters = federated_average(
                updates
            )

            set_model_parameters(
                self.global_model,
                parameters
            )

            validation = evaluate_model(
                self.global_model,
                self.X_val,
                self.y_val
            )

            average_loss = (
                weighted_loss / total_samples
            )

            record = {
                "round": round_id,
                "clients": len(self.clients),
                "training_loss": average_loss,
                "communication_bytes": (
                    self.total_communication_bytes
                ),
                **validation
            }

            self.history.append(record)

            print(
                f"Round {round_id:02d}/{self.rounds} | "
                f"Loss: {average_loss:.4f} | "
                f"Val Accuracy: "
                f"{validation['accuracy']:.4f} | "
                f"Val AUC: "
                f"{validation['roc_auc']:.4f}",
                flush=True
            )

        return self.global_model
