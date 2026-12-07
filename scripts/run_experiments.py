#!/usr/bin/env python3
"""Entrypoint reproducible para análisis locales y simulaciones SENTINEL."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sentinel.analyze import analyze
from sentinel.distance_model import dump as dump_distance
from sentinel.mesh_sim import simulate

EXPERIMENTS = ("E01", "E02", "E03", "E04", "E04-S")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_command(command: list[str], output: Path) -> tuple[int, float]:
    started = time.perf_counter()
    completed = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True)
    elapsed = round(time.perf_counter() - started, 4)
    output.write_text(completed.stdout, encoding="utf-8")
    return completed.returncode, elapsed


def execute(experiment: str, base_output: Path, seed: int, count: int, n: int,
            distance_seed: int = 20261123) -> dict:
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    output = base_output / experiment.lower().replace("-", "_")
    output.mkdir(parents=True, exist_ok=False)

    result = {
        "experiment": experiment,
        "started_at_utc": stamp,
        "environment": {"python": sys.version.split()[0], "platform": platform.platform()},
        "procedencia": "",
        "exit_code": 0,
        "elapsed_seconds": 0.0,
        "outputs": [],
    }

    if experiment in ("E01", "E02"):
        result["procedencia"] = "ANALISIS_RETROSPECTIVO_NO_NUEVA_MEDICION"
        analyzed = analyze(out=str(output / "analisis_observados.json"))
        result["summary"] = analyzed
        selected = ("e01" if experiment == "E01" else "e02_hot")
        result["resultados"] = analyzed[selected]
    elif experiment == "E03":
        result["procedencia"] = "MEDIDO_HTTP_LOCALHOST_REPETICION"
        code, elapsed = run_command(
            [sys.executable, str(ROOT / "scripts/benchmark_e03_local.py"),
             "--output-dir", str(output)],
            output / "stdout.log")
        result["exit_code"] = code
        result["elapsed_seconds"] = elapsed
    elif experiment == "E04":
        result["procedencia"] = "SIMULADO_NO_RF"
        _, summary = simulate(seed=seed, count=count, fail_after=count // 2,
                              output=str(output / "eventos_e04.csv"))
        result["summary"] = summary
        result["resultados"] = summary
    elif experiment == "E04-S":
        result["procedencia"] = "SIMULACION_PARAMETRICA_NO_RF"
        summary = dump_distance(output, seed=distance_seed, n_per_condition=n)
        result["summary"] = {"seed": distance_seed, "n_por_condicion": n,
                             "filas": len(summary)}
        result["resultados"] = summary

    manifest = {}
    for path in sorted(output.rglob("*")):
        if path.is_file():
            manifest[path.relative_to(output).as_posix()] = sha256(path)
    (output / "SHA256SUMS.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "execution.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("experiments", nargs="+", choices=EXPERIMENTS)
    parser.add_argument("--output-root", default="runs/experiment_runs")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--seed-e04-s", type=int, default=20261123)
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--n", type=int, default=200)
    args = parser.parse_args()

    if args.seed < 0:
        parser.error("--seed debe ser mayor o igual a cero")
    if args.seed_e04_s < 0:
        parser.error("--seed-e04-s debe ser mayor o igual a cero")
    if args.count < 1:
        parser.error("--count debe ser mayor que cero")
    if args.n < 1:
        parser.error("--n debe ser mayor que cero")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = (ROOT / args.output_root / stamp).resolve()
    base.mkdir(parents=True, exist_ok=False)

    exit_code = 0
    summary = {"experimentos": [], "base_output": str(base)}
    for experiment in args.experiments:
        try:
            result = execute(experiment, base, args.seed, args.count, args.n,
                             args.seed_e04_s)
            summary["experimentos"].append(result)
            if result["exit_code"] != 0:
                exit_code = result["exit_code"]
        except Exception as exc:
            print(f"ERROR {experiment}: {type(exc).__name__}: {exc}", file=sys.stderr)
            exit_code = 1
            summary["experimentos"].append({"experiment": experiment,
                                             "exit_code": 1, "error": str(exc)})

    (base / "execution_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
