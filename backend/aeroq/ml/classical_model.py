"""Classical PyTorch GRU baseline for UAV health classification."""

import torch
import torch.nn as nn


class ClassicalGRUClassifier(nn.Module):
    """GRU sequence encoder + classical MLP classification head."""

    def __init__(
        self,
        input_size: int = 7,
        hidden_size: int = 32,
        num_classes: int = 3,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        self.norm = nn.LayerNorm(input_size)
        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=1,
            batch_first=True,
        )
        self.head = nn.Sequential(
            nn.Linear(hidden_size, 16),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(16, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.norm(x)
        _, h_n = self.gru(x)
        features = h_n[-1]
        return self.head(features)
