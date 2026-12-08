"""Planned module: evaluate. Not implemented yet."""

import torch
import numpy as np

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    brier_score_loss,
    log_loss
)


def predict_probabilities(model, X):

    model.eval()

    X_tensor = torch.tensor(
        X, dtype=torch.float32
    )

    with torch.no_grad():

        probabilities = (
            model.predict_probability(X_tensor)
            .cpu()
            .numpy()
        )

    return probabilities


def evaluate_predictions(y, probabilities):

    predictions = (
        probabilities >= 0.5
    ).astype(int)

    return {
        "accuracy": float(
            accuracy_score(y, predictions)
        ),

        "precision": float(
            precision_score(
                y, predictions, zero_division=0
            )
        ),

        "recall": float(
            recall_score(
                y, predictions, zero_division=0
            )
        ),

        "f1": float(
            f1_score(
                y, predictions, zero_division=0
            )
        ),

        "roc_auc": float(
            roc_auc_score(y, probabilities)
        ),

        "brier_score": float(
            brier_score_loss(y, probabilities)
        ),

        "loss": float(
            log_loss(
                y, probabilities, labels=[0, 1]
            )
        )
    }


def evaluate_model(model, X, y):

    probabilities = predict_probabilities(
        model, X
    )

    return evaluate_predictions(
        y, probabilities
    )
