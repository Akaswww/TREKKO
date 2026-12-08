"""Planned module: model. Not implemented yet."""

import torch
import torch.nn as nn


class TrekkoLinkModel(nn.Module):

    def __init__(self, input_size=10):

        super().__init__()

        self.network = nn.Sequential(

            nn.Linear(input_size, 64),
            nn.ReLU(),

            nn.Linear(64, 32),
            nn.ReLU(),

            nn.Linear(32, 1)
        )

    def forward(self, x):

        return self.network(x).squeeze(-1)

    def predict_probability(self, x):

        return torch.sigmoid(self.forward(x))
