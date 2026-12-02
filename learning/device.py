"""Device selection for optional PyTorch acceleration."""
from __future__ import annotations

import os
from typing import Any
import torch


def available_device(requested: str | None = None) -> torch.device:
    """Resolve auto/cpu/cuda/mps and fail clearly for unavailable requests."""
    name = (requested or os.environ.get("TORCH_DEVICE", "auto")).lower()
    if name == "auto":
        if torch.cuda.is_available():
            return torch.device("cuda")
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return torch.device("mps")
        return torch.device("cpu")
    device = torch.device(name)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is unavailable in this PyTorch runtime")
    if device.type == "mps" and not (hasattr(torch.backends, "mps") and torch.backends.mps.is_available()):
        raise RuntimeError("MPS was requested but is unavailable; use native Apple Silicon PyTorch")
    if device.type not in {"cpu", "cuda", "mps"}:
        raise ValueError(f"unsupported training device: {name}")
    return device


def rng_state() -> dict:
    state = {"torch_cpu": torch.get_rng_state()}
    if torch.cuda.is_available():
        state["torch_cuda"] = torch.cuda.get_rng_state_all()
    return state


def cpu_snapshot(value: Any) -> Any:
    """Move checkpoint tensors to CPU so artifacts load on other devices."""
    if isinstance(value, torch.Tensor):
        return value.detach().cpu().clone()
    if isinstance(value, dict):
        return {key: cpu_snapshot(item) for key, item in value.items()}
    if isinstance(value, list):
        return [cpu_snapshot(item) for item in value]
    if isinstance(value, tuple):
        return tuple(cpu_snapshot(item) for item in value)
    return value
