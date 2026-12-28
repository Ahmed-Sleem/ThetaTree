import subprocess
import sys

print("python", sys.version.split()[0], flush=True)
subprocess.run(["nvidia-smi"], check=False)
try:
    import torch
    print("torch", torch.__version__, "cuda", torch.cuda.is_available(), flush=True)
    if torch.cuda.is_available():
        print("gpu", torch.cuda.get_device_name(0), flush=True)
        x = torch.randn(256, 256, device="cuda")
        print("matmul ok", float((x @ x).sum()) != 0.0, flush=True)
except Exception as exc:  # report, do not hide
    print("torch error", repr(exc), flush=True)
print("SMOKE_OK", flush=True)
