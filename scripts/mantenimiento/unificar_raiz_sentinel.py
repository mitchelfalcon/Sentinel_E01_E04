#!/usr/bin/env python3
"""Move the existing SENTINEL import into its repository root, without publishing."""
import argparse
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys

BRANCH = "integration/sentinel-completo"
SOURCE = Path("sentinel_completo")
DIRS = ("archive", "assets", "docs", "experiments", "local_review",
        "phases", "releases", "src", "web")
PRIVATE = ("local_review/", "archive/packages/")
EXTRA_RULES = "\n# SENTINEL: local-only material\n/local_review/\n/archive/packages/\n/reorganizar_sentinel.py\n"

def fail(message):
    raise RuntimeError(message)

def git(*args, input=None, allowed=(0,)):
    p = subprocess.run(["git", *args], input=input, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if p.returncode not in allowed:
        fail(p.stderr.decode(errors="replace").strip() or
             f"git {args[0]}: codigo {p.returncode}")
    return p.stdout

def zdecode(data):
    return [os.fsdecode(x) for x in data.split(b"\0") if x]

def zencode(paths):
    return b"".join(os.fsencode(str(p)) + b"\0" for p in paths)

def occupied(path):
    if path.exists() or path.is_symlink():
        return True
    if not path.parent.is_dir():
        return False
    return any(p.name.casefold() == path.name.casefold() for p in path.parent.iterdir())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--apply", action="store_true")
    parser.add_argument("--repo", default="/mnt/c/Users/naile/source/repos/sentinel_integrado")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    os.chdir(repo)
    if Path(os.fsdecode(git("rev-parse", "--show-toplevel")).strip()).resolve() != repo:
        fail("No estas en la raiz del repositorio.")
    if git("branch", "--show-current").decode().strip() != BRANCH:
        fail("Rama incorrecta. Usa integration/sentinel-completo.")
    if not SOURCE.is_dir() or SOURCE.is_symlink():
        fail("sentinel_completo no existe como directorio normal. Puede que ya este integrado.")
    if git("status", "--porcelain", "--untracked-files=no"):
        fail("Hay cambios registrados o preparados. Revisa git status antes de mover.")
    if not Path(".gitignore").is_file() or not (SOURCE / ".gitignore").is_file():
        fail("Falta uno de los dos archivos .gitignore.")
    if Path(".gitignore").is_symlink() or (SOURCE / ".gitignore").is_symlink():
        fail("Los archivos .gitignore no deben ser enlaces simbolicos.")

    expected = set(DIRS) | {"README.md", "PROJECT_INDEX.md", ".gitignore"}
    actual = {p.name for p in SOURCE.iterdir()}
    if expected != actual:
        fail(f"Contenido distinto del inventario: faltan {sorted(expected-actual)}; "
             f"sobran {sorted(actual-expected)}. No se modifico nada.")
    moves = []
    for name in DIRS:
        src = SOURCE / name
        if not src.is_dir() or src.is_symlink():
            fail(f"Directorio no valido: {src}")
        if name == "docs" and Path("docs").is_dir():
            if Path("docs").is_symlink():
                fail("docs de la raiz es un enlace simbolico.")
            moves.extend((p, Path("docs") / p.name) for p in sorted(src.iterdir()))
        else:
            moves.append((src, Path(name)))
    moves.extend([(SOURCE / "README.md", Path("README_INTEGRATION.md")),
                  (SOURCE / "PROJECT_INDEX.md", Path("PROJECT_INDEX.md"))])
    for src, dst in moves:
        if occupied(dst):
            fail(f"Colision: {dst}. No se modifico nada.")

    tracked = zdecode(git("ls-files", "-z", "--", str(SOURCE)))
    for p in tracked:
        if any(p.startswith(f"{SOURCE}/{prefix}") for prefix in PRIVATE):
            fail(f"Hay material local ya registrado en Git: {p}. Revisalo primero.")
    ignored = zdecode(git("ls-files", "-z", "--others", "--ignored",
                          "--exclude-standard", "--", str(SOURCE)))

    def relocate(path):
        p = Path(path)
        for src, dst in moves:
            if p == src or src in p.parents:
                return str(dst / p.relative_to(src))
        if p == SOURCE / ".gitignore":
            return ".gitignore"
        fail(f"No se encontro destino para: {p}")

    print(f"REPOSITORIO: {repo}\nRAMA: {BRANCH}\n")
    for src, dst in moves:
        print(f"{src} -> {dst}")
    print(f"\n{len(moves)} movimientos; {len(tracked)} rutas registradas bajo sentinel_completo.")
    print(f"{len(ignored)} rutas ignoradas que deben seguir ignoradas.")
    print("Se mantienen los nombres internos y la estructura de los paquetes.")
    if not args.apply:
        print("\nVISTA PREVIA: no se modificaron archivos.")
        return

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup = repo.parent.parent / "backups" / f"sentinel_root_{stamp}"
    backup.mkdir(parents=True, exist_ok=False)
    root_ignore = Path(".gitignore").read_bytes()
    nested_ignore = (SOURCE / ".gitignore").read_bytes()
    # The previous verified full backup stays untouched. This checkpoint
    # preserves the current commit, both ignore files and the exact move plan.
    (backup / "root.gitignore.bak").write_bytes(root_ignore)
    (backup / "nested.gitignore.bak").write_bytes(nested_ignore)
    (backup / "moves.json").write_text(
        json.dumps([[str(a), str(b)] for a,b in moves], ensure_ascii=False, indent=2),
        encoding="utf-8")
    git("branch", f"backup/pre-root-{stamp}", "HEAD")
    old_and_new = sorted(set(tracked + [relocate(p) for p in tracked] + [".gitignore"]))
    (backup / "stage_paths.nul").write_bytes(zencode(old_and_new))
    (backup / "stage_paths.txt").write_text("\n".join(old_and_new) + "\n", encoding="utf-8")

    moved = []
    removed_docs = False
    removed_ignore = False
    try:
        Path(".gitignore").write_bytes(root_ignore + b"\n# SENTINEL: imported rules\n" +
                                      nested_ignore + EXTRA_RULES.encode())
        for src, dst in moves:
            if occupied(dst):
                fail(f"Colision durante el movimiento: {dst}")
            src.rename(dst)
            moved.append((src, dst))
            print(f"OK: {dst}", flush=True)
        if (SOURCE / "docs").exists():
            (SOURCE / "docs").rmdir()
            removed_docs = True
        # The nested ignore file has been preserved in the checkpoint.
        (SOURCE / ".gitignore").unlink()
        removed_ignore = True
        SOURCE.rmdir()

        expected_ignored = {relocate(p) for p in ignored}
        if expected_ignored:
            actual_ignored = set(zdecode(git("check-ignore", "--no-index", "-z",
                "--stdin", input=zencode(sorted(expected_ignored)), allowed=(0,1))))
            if expected_ignored - actual_ignored:
                fail("Algunos archivos antes ignorados dejarian de estarlo. "
                     "Se revertiran los movimientos.")
        for prefix in PRIVATE:
            # check-ignore on a representative child, even if directory empty
            if subprocess.run(["git", "check-ignore", "-q", "--no-index",
                               "--", prefix + ".sentinel_ignore_probe"]).returncode != 0:
                fail(f"No se conserva la exclusion de {prefix}.")

    except BaseException:
        print("\nERROR: revirtiendo movimientos completados.", file=sys.stderr)
        SOURCE.mkdir(exist_ok=True)
        if removed_docs:
            (SOURCE / "docs").mkdir(exist_ok=True)
        if removed_ignore:
            (SOURCE / ".gitignore").write_bytes(nested_ignore)
        for src, dst in reversed(moved):
            if occupied(src):
                fail(f"No se puede revertir {dst}: origen ocupado. Consulta {backup}")
            dst.rename(src)
        Path(".gitignore").write_bytes(root_ignore)
        print("Movimientos revertidos.", file=sys.stderr)
        raise

    print("\nRAIZ UNIFICADA. No se ejecuto git add, commit, push ni merge.")
    print(f"Checkpoint y registro: {backup}")
    print(f"Lista literal para preparar SOLO rutas antes registradas:\n{backup / 'stage_paths.nul'}")
    print("Revisa referencias antiguas, datos privados y archivos grandes antes de preparar o publicar.")

if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError, KeyboardInterrupt) as exc:
        sys.exit(f"ERROR: {exc}")
