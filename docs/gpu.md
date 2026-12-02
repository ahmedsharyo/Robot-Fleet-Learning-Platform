# Optional training acceleration

CPU remains the default. Both training CLIs accept `--device auto|cpu|cuda|mps` and read `TORCH_DEVICE` when the flag is omitted. `auto` prefers CUDA, then MPS, then CPU. An explicitly requested but unavailable accelerator fails with a useful error rather than silently choosing CPU. Training metadata records the resolved device.

## Apple Silicon

Use the ordinary macOS Python environment. PyTorch's macOS package can use MPS where available; set `TORCH_DEVICE=mps` to require MPS, or leave `auto` to allow CPU fallback. Keep MuJoCo on CPU. Some PyTorch operations may not be implemented on MPS; PyTorch can fall back for supported fallback operations with `PYTORCH_ENABLE_MPS_FALLBACK=1`, at a possible performance cost.

```bash
make setup
PYTHONPATH=. .venv/bin/python -m learning.bc.train DATASET_PATH ./artifacts/bc.pt --device auto
PYTHONPATH=. .venv/bin/python -m learning.ppo.train --env Reacher-v5 --steps 20000 --output ./artifacts/ppo.pt --device auto
```

## NVIDIA CUDA with Compose

The overlay in `docker-compose.gpu.yml` is opt-in and reserves one NVIDIA GPU for the worker container. It requires a Linux host with an NVIDIA driver, NVIDIA Container Toolkit, and a compatible CUDA-enabled PyTorch wheel. The default wheel index is CUDA 12.8; override `TORCH_CUDA_INDEX_URL` at build time for another supported channel. The official [PyTorch installation selector](https://pytorch.org/get-started/locally/) should be used to confirm the wheel channel against the host driver.

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml --profile gpu up --build
docker compose -f docker-compose.yml -f docker-compose.gpu.yml --profile gpu run --rm simulation-worker python -m learning.bc.train DATASET_PATH /workspace/artifacts/bc.pt --device cuda
```

The same `run` form works with `learning.ppo.train` and its CLI arguments. This launches the trainer directly in the CUDA-enabled worker image. The current scheduler worker still lacks BC/PPO job handlers. Docker Compose GPU reservations follow the NVIDIA device reservation mechanism in the [Compose GPU guide](https://docs.docker.com/compose/how-tos/gpu-support/).

## Scope

MuJoCo simulation and trajectory collection remain CPU workloads. CUDA or MPS accelerates PyTorch training only. GPU performance, MPS operator coverage, and cross-device reproducibility vary by hardware and PyTorch release; this repository includes no measured accelerator speedup.
