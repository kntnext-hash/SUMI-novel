"""Build a Windows ZIP from a frozen game, then extract and verify every file."""
import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

from build_windows_review import build, digest
from package_windows_review import package


def hashes(root):
    return {p.relative_to(root).as_posix(): digest(p) for p in root.rglob("*") if p.is_file()}


def compare(label, expected, actual):
    changed = sorted(k for k in expected.keys() | actual.keys() if expected.get(k) != actual.get(k))
    if changed:
        raise ValueError(f"{label}: {len(changed)} differences: {changed[:12]}")


def restore_project(checksums, base_game, overlay, project):
    """Reconstruct exact frozen bytes from the r4 distribution and committed overlay."""
    for name, checksum in checksums.items():
        relative = Path(name)
        if relative.is_absolute() or relative.drive or ".." in relative.parts:
            raise ValueError(f"Invalid frozen path: {name}")
        target = project / "game" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        for root in (overlay, base_game):
            source = root / relative
            if not source.is_file():
                continue
            if digest(source) == checksum:
                shutil.copyfile(source, target)
                break
            # A Windows Git checkout may have converted text line endings.
            if source.suffix.lower() in {".rpy", ".json", ".md", ".txt"}:
                lf = source.read_bytes().replace(b"\r\n", b"\n")
                matches = next((data for data in (lf, lf.replace(b"\n", b"\r\n"))
                                if hashlib.sha256(data).hexdigest() == checksum), None)
                if matches is not None:
                    target.write_bytes(matches)
                    break
        else:
            raise ValueError(f"Frozen file unavailable in overlay and base: {name}")


def run(freeze, engine, destination, name, base_game=None, overlay=None):
    if destination.exists() or Path(name).name != name or name in ("", ".", ".."):
        raise ValueError("Choose a new destination and a single folder name.")
    frozen_digest = digest(freeze)
    record = json.loads(freeze.read_text(encoding="utf-8"))
    project = Path(record["runtime"]).resolve()
    game = Path(record["game"]).resolve()
    if bool(base_game) != bool(overlay):
        raise ValueError("Use --base-game and --overlay together.")
    if not base_game and game != project / "game":
        raise ValueError("Frozen game is outside its runtime.")
    expected_game = {p: h.lower() for p, h in record["checksums"].items()}
    if not expected_game or "script.rpy" not in expected_game:
        raise ValueError("Frozen game checksums are incomplete.")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        work = Path(temp)
        if base_game:
            project = work / "restored"
            restore_project(expected_game, base_game, overlay, project)
        output = work / name
        build(engine, project, output)
        compare("packaged game vs freeze", expected_game, hashes(output / "game"))
        manifest_path = output / "build_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected = {r["path"]: r["sha256"] for r in manifest["files"]}
        expected["build_manifest.json"] = digest(manifest_path)
        delivery = work / "delivery"
        delivery.mkdir()
        archive = delivery / (name + ".zip")
        package(output, archive)
        extracted = delivery / "extracted"
        with zipfile.ZipFile(archive) as zipped:
            zipped.extractall(extracted)
        compare("extracted ZIP vs build", {name + "/" + p: h for p, h in expected.items()}, hashes(extracted))
        if frozen_digest != digest(freeze):
            raise ValueError("Freeze record changed during packaging.")
        report = {"freeze_sha256": frozen_digest, "zip_sha256": digest(archive),
                  "engine_source": str(engine.resolve()), "freeze": str(freeze.resolve()),
                  "game_files_verified": len(expected_game), "zip_files_verified": len(expected)}
        (delivery / "verified.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        delivery.rename(destination)
        print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freeze", type=Path)
    parser.add_argument("engine", type=Path, help="Clean Windows runtime with the bundled Ren'Py libraries.")
    parser.add_argument("destination", type=Path)
    parser.add_argument("name")
    parser.add_argument("--base-game", type=Path, help="Extracted r4 game directory for a fresh checkout.")
    parser.add_argument("--overlay", type=Path, help="Next-version generated/game directory from the same release commit.")
    args = parser.parse_args()
    run(args.freeze, args.engine, args.destination, args.name, args.base_game, args.overlay)
