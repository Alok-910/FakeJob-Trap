# FAKE JOB TRAP — Local GPU Environment

**Status:** Local CUDA execution verified on 19 November 2026
**Purpose:** Prepare the project’s isolated local PyTorch environment for later BiLSTM training. No model was trained during setup.

## Verified machine and environment

| Item | Verified value |
|---|---|
| Operating system | Windows 11, 64-bit |
| Python | 3.12.10, 64-bit |
| Python executable | `python` |
| GPU | NVIDIA GeForce RTX 4050 Laptop GPU |
| NVIDIA driver | 591.66 |
| Driver-reported CUDA compatibility | 13.1 |
| `nvidia-smi` memory at inspection | 1,036 MiB used of 6,141 MiB |
| PyTorch | 2.7.0+cu128 |
| PyTorch CUDA runtime | 12.8 |
| NumPy | 2.5.5 |
| Project environment | `.venv-gpu` |

The official PyTorch selector was consulted for Windows, pip, Python and CUDA 12.8. The installation used the official `download.pytorch.org` CUDA 12.8 package index. The selected CUDA runtime is compatible with the installed driver: NVIDIA documents Windows driver 528.33 or newer for CUDA 12.x minor-version compatibility; this system has driver 591.66. See the [PyTorch installation selector](https://pytorch.org/get-started/locally/) and [NVIDIA CUDA compatibility table](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html).

The existing `.venv` was left unchanged. It still contains TensorFlow 2.21.0 from the prior environment work; this GPU environment does not install or use TensorFlow.

## CUDA verification

The final verification ran using `.venv-gpu` and produced these results:

- `torch.__version__`: `2.7.0+cu128`
- `torch.version.cuda`: `12.8`
- `torch.cuda.is_available()`: `True`
- Detected device: `NVIDIA GeForce RTX 4050 Laptop GPU`
- Free/total memory reported by PyTorch at verification: 5,318,377,472 / 6,438,780,928 bytes
- A pair of 1024 × 1024 tensors was created on CUDA and multiplied; after `torch.cuda.synchronize()`, the result was on `cuda:0` with shape `(1024, 1024)`.
- **Result: actual GPU computation passed.**
- `pip check`: no broken requirements.

The GPU memory reading is a point-in-time value and can vary as other applications use the display GPU. No Windows Application Control error occurred during PyTorch import or GPU computation.

## Reproduction and activation

From PowerShell in the project root, create the isolated environment (already created on this machine) and activate it:

```powershell
& 'python' -m venv .venv-gpu
.\.venv-gpu\Scripts\Activate.ps1
```

Install the CUDA-enabled PyTorch build from the official PyTorch index and NumPy from official PyPI:

```powershell
python -m pip install torch==2.7.0+cu128 --index-url https://download.pytorch.org/whl/cu128
python -m pip install numpy==2.5.5 --index-url https://pypi.org/simple
```

The same direct dependencies are recorded in `requirements-gpu.txt`. The `+cu128` version and PyTorch index select the CUDA wheel; do not replace this with an unqualified CPU-only build. CUDA runtime libraries arrive through the PyTorch wheel and its dependencies; the system NVIDIA driver remains required.

Verify the local device and an actual operation:

```powershell
python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available()); a=torch.randn((1024,1024),device='cuda'); b=torch.randn((1024,1024),device='cuda'); c=a@b; torch.cuda.synchronize(); print(torch.cuda.get_device_name(0), c.device, tuple(c.shape))"
```

To leave the environment, run `deactivate`. `.venv-gpu/` is excluded from Git.

## Scope and remaining limitations

- Only PyTorch and NumPy were installed as direct project dependencies; the other packages in the environment are PyTorch runtime dependencies.
- No model code, dataset changes, model training, or evaluation occurred.
- The GPU has approximately 6 GiB total reported memory. Later batch size, sequence length and embedding/LSTM dimensions must be chosen within that limit.
- CUDA availability and matrix multiplication were tested locally; training performance and memory use have not yet been measured.
