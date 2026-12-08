"""Create local .skill bundles for optional Multica import."""
from __future__ import annotations

import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ("coding", "researching", "organizing")


def export_skills(language: str, output: Path) -> list[Path]:
    skills = REPO_ROOT / "skills" / language
    pairs = [(skills / name / "SKILL.md", output / f"{name}.skill") for name in WORKFLOWS]
    for source, bundle in pairs:
        if not source.is_file():
            raise FileNotFoundError(f"missing skill: {source}")
        if bundle.exists() or bundle.is_symlink():
            raise FileExistsError(f"bundle already exists: {bundle}; choose a new output directory")

    output.mkdir(parents=True, exist_ok=True)
    for source, bundle in pairs:
        with ZipFile(bundle, "x", compression=ZIP_DEFLATED) as archive:
            archive.write(source, arcname="SKILL.md")
    return [bundle for _, bundle in pairs]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("en", "zh_cn"), default="en")
    parser.add_argument("--output", type=Path, required=True, help="directory for the new .skill bundles")
    args = parser.parse_args()
    try:
        for bundle in export_skills(args.lang, args.output):
            print(bundle)
    except OSError as exc:
        parser.exit(1, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
