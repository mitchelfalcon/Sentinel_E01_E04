#!/usr/bin/env python3
"""Integracion conservadora de SENTINEL P0. No sobrescribe ni borra archivos."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import tempfile

RUN_ID = "20261205T091010384030Z_fbb36c36"
PACKAGE_HASH = "e799b62f35d42e66d7adbbe4dc31b9f504f31e7589cb5016ad2f20c86c736a85"
RUN_HASH = "6bfff1e479797363acc0cf4ef39e987f7dae6ec5a873b786417144a05c6f5643"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(ok, message):
    if not ok:
        raise SystemExit("DETENIDO: " + message)

def safe_path(root, rel):
    rel = PurePosixPath(rel)
    require(not rel.is_absolute() and ".." not in rel.parts and bool(rel.parts)
            and "\\" not in str(rel), "ruta no permitida: " + str(rel))
    p = root
    for part in rel.parts:
        p = p / part
        require(not p.is_symlink(), "enlace simbolico: " + str(p))
    return p

def read_verified(root, rel, digest):
    p = safe_path(root, rel)
    require(p.is_file(), "falta " + str(p))
    data = p.read_bytes()
    require(sha(data) == digest, "hash diferente: " + str(p))
    return data

def destination(rel):
    if rel == "README.md":
        return "docs/p0/README_ORIGINAL.md"
    if rel.startswith(("sentinel_cierre/", "tests/")):
        return rel
    for prefix, target in [
        ("firmware/", "firmware/p0_candidate/"),
        ("docs/", "docs/p0/"),
        ("plantillas/", "data/plantillas/p0/"),
        ("sample_results/", "evidence/p0/sample_results/"),
    ]:
        if rel.startswith(prefix):
            return target + rel[len(prefix):]
    raise SystemExit("Ruta no clasificada: " + rel)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--run", type=Path, help="Carpeta de corrida local ya verificada")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--retire", action="store_true",
                      help="Trasladar paquete original fuera del repo, sin borrar")
    a = p.parse_args()
    repo = a.repo.resolve()
    base = repo.parent.parent / "backups"
    kit = safe_path(repo, "SENTINEL_CIERRE_P0")
    require(kit.is_dir() and base.is_dir(), "no se encontro paquete o backups")
    branch = subprocess.check_output(["git", "-C", str(repo), "branch", "--show-current"], text=True).strip()
    require(branch == "integration/sentinel-completo", "rama inesperada: " + branch)
    run = a.run.resolve() if a.run else None
    if run is None:
        matches = sorted({x.resolve() for x in base.glob("sentinel_p0_*/corridas/" + RUN_ID) if x.is_dir()})
        require(len(matches) == 1, "indica la corrida exacta con --run; encontradas: " + str(matches))
        run = matches[0]
    require(run.name == RUN_ID and run.is_dir(), "corrida distinta a la auditada")
    package = read_verified(kit, "SHA256SUMS.txt", PACKAGE_HASH)
    run_manifest = read_verified(run, "SHA256SUMS.json", RUN_HASH)
    files = []
    declared = set()
    for line in package.decode("utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        require(rel not in declared, "entrada repetida")
        declared.add(rel)
        files.append((str(kit / rel), destination(rel), read_verified(kit, rel, digest)))
    require(len(declared) == 32, "numero de archivos inesperado")
    rm = json.loads(run_manifest)
    require(len(rm) == 6, "manifiesto de corrida inesperado")
    for rel, digest in rm.items():
        files.append((str(run / rel), f"evidence/p0/reproduced/{RUN_ID}/{rel}", read_verified(run, rel, digest)))
    run_names = {x.relative_to(run).as_posix() for x in run.rglob("*") if x.is_file()}
    require(run_names == set(rm) | {"SHA256SUMS.json"}, "archivos extra o ausentes en corrida")
    files += [
        (str(run / "SHA256SUMS.json"), f"evidence/p0/reproduced/{RUN_ID}/SHA256SUMS.json", run_manifest),
        (str(kit / "SHA256SUMS.txt"), "evidence/p0/original_package_SHA256SUMS.txt", package),
    ]
    summary = json.loads((run / "summary.json").read_bytes())
    for rel, digest in summary["source_sha256"].items():
        read_verified(kit, "sentinel_cierre/" + rel, digest)
    read_verified(repo, "lab_sentinel/radio.py", summary["reference_radio_sha256"])
    require(json.loads((repo / "lab_sentinel/radio_config.json").read_bytes()) ==
            json.loads((run / "config.json").read_bytes())["radio_reference"],
            "configuracion RF distinta a la corrida; no se altera automaticamente")
    note = f"""# Integracion P0 y cierre 05-09

- 05: simulacion local WSL reproducida; corrida `{RUN_ID}`, seis archivos verificados.
- 06: firmware TX/RX objetivo y conciliacion del protocolo, PEND.
- 07: exportacion y prueba offline definitiva, PEND.
- 08: integracion editorial del whitepaper, PEND.
- 09: auditoria y publicacion GitHub/Codespaces, PEND.

Codigo: `sentinel_cierre/`; pruebas: `tests/test_closure.py`.
Firmware candidato (no firmware RF original): `firmware/p0_candidate/`.
Plantillas fisicas vacias: `data/plantillas/p0/`.
Evidencia de muestra: `evidence/p0/sample_results/`.
Evidencia WSL: `evidence/p0/reproduced/{RUN_ID}/`.
El manifiesto original conserva rutas del paquete original; consultar el mapa
externo de integracion para las nuevas rutas. Los manifiestos dentro de las
corridas conservan su estructura y pueden verificarse directamente.

Los modelos son MOD/EST, no mediciones fisicas. E05, malla fisica, S11, S-01
y E06 siguen PEND. Piloto y presupuesto se recuperan de los documentos
existentes; no se presumen permisos ni cotizaciones firmadas.
"""
    files.append(("NOTA_NUEVA", "docs/p0/indice-integracion.md", note.encode("utf-8")))
    names = set()
    added = []
    for source, rel, data in files:
        require(rel.casefold() not in names, "colision en destino: " + rel)
        names.add(rel.casefold())
        dest = safe_path(repo, rel)
        if dest.exists():
            require(dest.is_file() and dest.read_bytes() == data, "colision: " + rel)
            print("IGUAL", rel)
        else:
            added.append((dest, data))
            print("NUEVO", rel)
    extras = sorted(x.relative_to(kit).as_posix() for x in kit.rglob("*")
                    if (x.is_file() or x.is_symlink())
                    and x.relative_to(kit).as_posix() not in declared | {"SHA256SUMS.txt"})
    print(f"Archivos nuevos: {len(added)}; identicos: {len(files)-len(added)}")
    if extras:
        print("Archivos adicionales del paquete (no integrados):")
        for x in extras[:40]:
            print(" EXTRA", x)
        print("Total extras:", len(extras))
    if not a.apply and not a.retire:
        print("PLAN: no se modifico nada.")
        return
    if a.retire:
        require(not added, "integracion incompleta; ejecutar --apply y pruebas primero")
        require(not extras, "revisar archivos adicionales antes de trasladar el paquete")
        tracked = subprocess.check_output(["git", "-C", str(repo), "ls-files", "--", "SENTINEL_CIERRE_P0/"])
        require(not tracked.strip(), "paquete original registrado en Git; revisar antes de mover")
        out = Path(tempfile.mkdtemp(prefix="sentinel_p0_paquete_conservado_", dir=base))
        target = out / kit.name
        kit.rename(target)
        # Verify the same bytes after the reversible move.
        read_verified(target, "SHA256SUMS.txt", PACKAGE_HASH)
        for line in package.decode("utf-8").splitlines():
            digest, rel = line.split("  ", 1)
            read_verified(target, rel, digest)
        print("PAQUETE ORIGINAL CONSERVADO:", target)
        return
    # Exclusive creation, never overwrite. On failure, rerun plan to inspect.
    out = Path(tempfile.mkdtemp(prefix="sentinel_p0_integracion_", dir=base))
    with (out / "mapa_integracion.csv").open("x", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["origen", "destino", "sha256"])
        for source, rel, data in files:
            w.writerow([source, rel, sha(data)])
    for dest, data in added:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write(data)
    for _, rel, data in files:
        read_verified(repo, rel, sha(data))
    print("INTEGRACION VERIFICADA:", len(files), "archivos")
    print("MAPA:", out / "mapa_integracion.csv")
    print("No se movio el paquete original ni se hicieron operaciones Git de escritura.")

if __name__ == "__main__":
    main()
