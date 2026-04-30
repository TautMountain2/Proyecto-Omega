"""Regenerate gRPC Python stubs from protos/mensaje.proto."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "omegatmpro" / "backend" / "interfaces" / "grpc" / "generated"
PROTO = ROOT / "protos" / "mensaje.proto"

OUT.mkdir(parents=True, exist_ok=True)
cmd = [
    sys.executable,
    "-m",
    "grpc_tools.protoc",
    f"-I{PROTO.parent}",
    f"--python_out={OUT}",
    f"--pyi_out={OUT}",
    f"--grpc_python_out={OUT}",
    str(PROTO),
]
subprocess.check_call(cmd)
pb2_grpc = OUT / "mensaje_pb2_grpc.py"
text = pb2_grpc.read_text(encoding="utf-8")
text = text.replace("import mensaje_pb2 as mensaje__pb2", "from . import mensaje_pb2 as mensaje__pb2")
pb2_grpc.write_text(text, encoding="utf-8")
print("Stubs gRPC regenerados correctamente.")
