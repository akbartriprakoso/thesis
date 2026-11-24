#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


SOURCE_TITLE = "Image Dataset of Oil Palm Leaf Diseases"
SOURCE_CITATION = (
    "Rahmanto, Oky; Julianto, Veri; Rusadi Arrahimi, Ahmad (2025), "
    f"“{SOURCE_TITLE}”, Mendeley Data, Version 1, "
    "https://doi.org/10.17632/cp65skff89.1"
)
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"


def load_rows(manifest_path: Path) -> list[dict[str, str]]:
    with manifest_path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def select_examples(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    selected: dict[str, dict[str, str]] = {}
    for label in ("healthy", "diseased"):
        train_rows = [row for row in rows if row["label"] == label and row["split"] == "train"]
        if not train_rows:
            raise ValueError(f"No train images are available for label {label!r}")
        selected[label] = min(
            train_rows,
            key=lambda row: (len(row["relative_path"]), row["relative_path"]),
        )
    return selected


def create_contact_sheet(paths: list[Path], labels: list[str], output_path: Path) -> None:
    target_size = (900, 450)
    footer_height = 110
    canvas = Image.new(
        "RGB",
        (target_size[0] * 2 + 90, target_size[1] + footer_height + 40),
        "white",
    )
    draw = ImageDraw.Draw(canvas)
    title_font = ImageFont.load_default(size=28)
    body_font = ImageFont.load_default(size=18)

    for index, (path, label) in enumerate(zip(paths, labels, strict=True)):
        with Image.open(path) as image:
            sample = ImageOps.fit(image.convert("RGB"), target_size)
        x = 20 + index * (target_size[0] + 50)
        canvas.paste(sample, (x, 20))
        draw.text(
            (x, target_size[1] + 35),
            f"{label.title()} (label sumber)",
            fill="black",
            font=title_font,
        )
    draw.text(
        (20, target_size[1] + 78),
        "Sumber dan lisensi tercantum dalam attribution.md",
        fill="black",
        font=body_font,
    )
    canvas.save(output_path, quality=95)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prepare attributed oil-palm leaf samples for the thesis proposal."
    )
    parser.add_argument(
        "--manifest", type=Path, default=Path("data/manifest_final.csv")
    )
    parser.add_argument(
        "--dataset-root",
        type=Path,
        default=Path("data/extracted/Image Dataset of Oil Palm Leaf Diseases"),
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/figures/proposal_samples")
    )
    args = parser.parse_args()

    rows = load_rows(args.manifest)
    selected = select_examples(rows)
    args.output.mkdir(parents=True, exist_ok=True)

    copied_paths: list[Path] = []
    attribution_rows: list[str] = []
    for label in ("healthy", "diseased"):
        row = selected[label]
        source_path = args.dataset_root / Path(row["relative_path"])
        if not source_path.is_file():
            raise FileNotFoundError(source_path)
        extension = source_path.suffix.casefold()
        destination_path = args.output / f"sample_{label}{extension}"
        shutil.copy2(source_path, destination_path)
        copied_paths.append(destination_path)
        attribution_rows.append(
            f"- **{label.title()}**: `{row['relative_path']}`; "
            f"`image_id={row['image_id']}`; `split={row['split']}`; "
            f"SHA-256 berkas `{row['sha256']}`."
        )

    contact_path = args.output / "proposal_samples_healthy_diseased.jpg"
    create_contact_sheet(
        copied_paths,
        ["Sehat / Healthy", "Sakit / Diseased"],
        contact_path,
    )
    attribution = f"""# Atribusi Contoh Citra Proposal

## Sumber

{SOURCE_CITATION}

Dataset dilisensikan di bawah **Creative Commons Attribution 4.0 International (CC BY 4.0)**. Teks lisensi: <{LICENSE_URL}>.

## Citra yang digunakan

{chr(10).join(attribution_rows)}

## Modifikasi yang dilakukan

- Berkas contoh disalin tanpa mengubah piksel sumber.
- `proposal_samples_healthy_diseased.jpg` merupakan tata letak baru berbentuk contact sheet yang meletakkan dua citra berdampingan dan menambahkan label tampilan. Piksel tidak dipakai ulang sebagai bukti performa model.
- Tidak ada modifikasi label sumber berdasarkan interpretasi peneliti.

## Caption usulan

**Gambar.** Contoh citra daun kelapa sawit berlabel “Sehat” dan “Sakit” dari *Image Dataset of Oil Palm Leaf Diseases* (Rahmanto, Julianto, & Rusadi Arrahimi, 2025). Gambar ditampilkan sebagai contoh data dan tidak merepresentasikan diagnosis jenis patogen. Lisensi: CC BY 4.0.

## Batas penafsiran

Label “Sakit” adalah label dataset. Gambar tidak membuktikan patogen, tingkat keparahan, atau rekomendasi agronomi.
"""
    (args.output / "attribution.md").write_text(attribution, encoding="utf-8")
    print(f"Prepared attributed examples in {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
