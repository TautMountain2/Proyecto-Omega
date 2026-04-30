"""Basic concurrent stress runner for the gRPC backend.

Example:
    python stress/stress_grpc.py --clients 20 --messages 2 --csv stress/results.csv
"""
from __future__ import annotations

import argparse
import csv
import statistics
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import grpc

from omegatmpro.backend.interfaces.grpc.generated import mensaje_pb2, mensaje_pb2_grpc


def worker(index: int, messages: int, target: str) -> dict:
    username = f"u{int(time.time())}{index:04d}"
    recipient = f"r{int(time.time())}{index:04d}"
    password = "12345678"
    start = time.perf_counter()
    ok = False
    error = ""
    try:
        channel = grpc.insecure_channel(target)
        auth = mensaje_pb2_grpc.AutenticadorStub(channel)
        mail = mensaje_pb2_grpc.MensajeriaStub(channel)
        auth.Registrar(mensaje_pb2.AuthenticationRequest(usuario=username, contrasena=password), timeout=5)
        auth.Registrar(mensaje_pb2.AuthenticationRequest(usuario=recipient, contrasena=password), timeout=5)
        login = auth.Autenticar(mensaje_pb2.AuthenticationRequest(usuario=username, contrasena=password), timeout=5)
        for i in range(messages):
            reply = mail.EnviarCorreo(
                mensaje_pb2.CorreoNuevo(
                    remitente=username,
                    destinatario=recipient,
                    asunto=f"stress {i}",
                    contenido="mensaje de estres",
                    token=login.token,
                ),
                timeout=5,
            )
            if not reply.exito:
                error = reply.mensaje
                break
        else:
            ok = True
    except Exception as exc:
        error = str(exc)
    elapsed_ms = (time.perf_counter() - start) * 1000
    return {"client": index, "ok": ok, "elapsed_ms": round(elapsed_ms, 3), "error": error}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clients", type=int, default=20)
    parser.add_argument("--messages", type=int, default=1)
    parser.add_argument("--target", default="127.0.0.1:50051")
    parser.add_argument("--csv", default="stress/results.csv")
    args = parser.parse_args()

    rows = []
    with ThreadPoolExecutor(max_workers=args.clients) as pool:
        futures = [pool.submit(worker, i, args.messages, args.target) for i in range(args.clients)]
        for future in as_completed(futures):
            rows.append(future.result())

    out = Path(args.csv)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["client", "ok", "elapsed_ms", "error"])
        writer.writeheader()
        writer.writerows(rows)

    times = [r["elapsed_ms"] for r in rows]
    successes = sum(1 for r in rows if r["ok"])
    print(f"Clientes: {args.clients}")
    print(f"Éxitos: {successes}/{args.clients}")
    print(f"Promedio ms: {statistics.mean(times):.2f}")
    print(f"Desv. est. ms: {statistics.pstdev(times):.2f}")
    print(f"CSV: {out}")


if __name__ == "__main__":
    main()
