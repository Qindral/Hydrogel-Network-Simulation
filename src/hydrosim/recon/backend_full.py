"""Shared whole-image tensor state and tensor construction. Tile workers update DEVICE here."""
from __future__ import annotations
import numpy as np
import torch


DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


DT = torch.float64


def _t(a, dtype=DT):
    return torch.as_tensor(np.asarray(a), dtype=dtype, device=DEVICE)
