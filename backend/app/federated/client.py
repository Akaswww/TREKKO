"""Planned module: client. Not implemented yet."""

import torch
import torch.nn as nn

from torch.utils.data import DataLoader, TensorDataset


def train_model(
    model,
    X,
    y,
    epochs=5,
    batch_size=64,
    learning_rate=0.001,
    seed=42
):

    model.train()

    X_tensor = torch.tensor(
        X, dtype=torch.float32
    )

    y_tensor = torch.tensor(
        y, dtype=torch.float32
    )

    dataset = TensorDataset(
        X_tensor, y_tensor
    )

    generator = torch.Generator()
    generator.manual_seed(seed)

    loader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=True,
        generator=generator
    )

    criterion = nn.BCEWithLogitsLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=learning_rate
    )

    losses = []

    for epoch in range(epochs):

        total_loss = 0.0

        for features, labels in loader:

            optimizer.zero_grad()

            logits = model(features)

            loss = criterion(
                logits, labels
            )

            loss.backward()

            optimizer.step()

            total_loss += (
                loss.item() * len(labels)
            )

        average_loss = (
            total_loss / len(dataset)
        )

        losses.append(average_loss)

    return losses


import flwr as fl
import numpy as np

from collections import OrderedDict

from .model import TrekkoLinkModel


def get_model_parameters(model):

    return [
        value.detach().cpu().numpy().copy()
        for value in model.state_dict().values()
    ]


def set_model_parameters(model, parameters):

    keys = list(model.state_dict().keys())

    if len(keys) != len(parameters):
        raise ValueError("Parameter count mismatch")

    state_dict = OrderedDict()

    for key, value in zip(keys, parameters):

        state_dict[key] = torch.tensor(
            value,
            dtype=model.state_dict()[key].dtype
        )

    model.load_state_dict(
        state_dict,
        strict=True
    )


class TrekkoFederatedClient(fl.client.NumPyClient):

    def __init__(self, client_id, X, y):

        self.client_id = client_id

        self.X = X
        self.y = y

        self.model = TrekkoLinkModel(
            input_size=10
        )

    def get_parameters(self, config):

        return get_model_parameters(
            self.model
        )

    def fit(self, parameters, config):

        # Receive the current global model.
        set_model_parameters(
            self.model,
            parameters
        )

        # Train using only this client's records.
        losses = train_model(
            self.model,
            self.X,
            self.y,
            epochs=int(
                config.get("local_epochs", 2)
            ),
            batch_size=64,
            learning_rate=0.001,
            seed=int(config.get("seed", 42))
        )

        # Return model weights, not raw records.
        return (
            self.get_parameters({}),
            len(self.y),
            {
                "training_loss": float(losses[-1])
            }
        )
