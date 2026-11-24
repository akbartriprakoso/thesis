#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


REPLACEMENTS = {
    "2. Berdasarkan metadata repositori, jumlah awal adalah 1.583 citra": (
        "2. Audit teknis terhadap arsip sumber pada 22 November 2026 memverifikasi "
        "1.583 citra yang dapat dibaca pada dua kelas: Sehat (684) dan Sakit "
        "(899). Seluruh file menjadi dasar manifest final; tidak ditemukan file "
        "rusak atau duplikat persis berdasarkan SHA-256."
    ),
    "Status verifikasi pada 18 November 2026:": (
        "Status verifikasi pada 22 November 2026: identitas rilis, dua kategori "
        "label, lisensi dataset, dan seluruh berkas arsip versi 1 telah diperiksa. "
        "Audit menemukan 1.583 file JPG yang dapat dibaca: 684 file Sehat dan 899 "
        "file Sakit. Tidak ditemukan file rusak maupun duplikat persis berdasarkan "
        "SHA-256. Pemeriksaan perceptual hash menghasilkan tiga pasangan kandidat "
        "yang telah direview visual; tidak ada pasangan yang dieksklusi otomatis. "
        "Audit teknis tidak memvalidasi ulang diagnosis biologis pada label sumber. "
        "Tabel 3.1 karena itu menyajikan distribusi aktual hasil audit, bukan hanya "
        "metadata rilis."
    ),
    "Batas interpretasi: angka pada artikel Rahmanto dkk. (2024)": (
        "Batas interpretasi: angka pada artikel Rahmanto dkk. (2024) adalah 1.119 "
        "citra (631 sehat dan 488 sakit); angka tersebut tidak digunakan sebagai "
        "jumlah pada rilis repositori 2025. Audit arsip V1 memverifikasi 1.583 "
        "citra sesuai metadata rilis. Arsip berukuran 137.334.296 byte dan ber-SHA-"
        "256 60255F274E1A6663FEC698599CB580B2C6EF4186D9F0A68A5085EF0D7B6E806B."
    ),
    "Audit dijalankan sebelum pemisahan data melalui:": (
        "Audit telah dijalankan sebelum pemisahan data melalui: (1) inventaris "
        "berkas dan label dari direktori sumber; (2) pemeriksaan keterbacaan, "
        "resolusi, dan format citra; (3) hash SHA-256 untuk deteksi duplikat "
        "identik; (4) perceptual hash untuk kandidat citra sangat mirip, diikuti "
        "peninjauan visual; (5) pencatatan pengecualian; dan (6) manifest final "
        "beserta group ID. Hasil audit mencatat 1.583 file valid, nol duplikat "
        "persis, dan tiga pasangan kandidat dekat. Seluruh kandidat dekat tetap "
        "berada pada folder sumber yang sama dan tidak melintasi split. Label "
        "sumber tidak diubah berdasarkan dugaan pribadi; keberadaan label adalah "
        "ground truth operasional dataset, bukan verifikasi diagnosis biologis."
    ),
    "Pembagian data dilakukan sesudah audit": (
        "Pembagian data dilakukan sesudah audit pada tingkat kelompok folder "
        "sumber. Dataset memuat 18 folder grup—10 grup Sakit dan 8 grup Sehat—"
        "yang dipertahankan utuh pada satu subset. Karena metadata foto asal, "
        "identitas daun, dan tanaman tidak tersedia, folder sumber dipakai sebagai "
        "proksi konservatif terhadap hubungan antarcitra, bukan sebagai bukti "
        "bahwa setiap crop berasal dari daun independen. Seed 42 menghasilkan "
        "1.119 citra train, 252 validation, dan 212 test. Test set telah dibekukan "
        "pada manifest final dan tidak digunakan untuk memilih hyperparameter, "
        "epoch, threshold, maupun arsitektur."
    ),
    "Apabila seluruh 1.583 citra tetap lolos pemeriksaan": (
        "Seluruh 1.583 citra lolos pemeriksaan teknis dan dipertahankan pada "
        "manifest final tanpa pengecualian. Karena pembagian dilakukan pada "
        "tingkat 18 folder sumber, rasio aktual tidak tepat 70%/15%/15%, tetapi "
        "mendekati target. Distribusi final tercantum pada Tabel 3.3."
    ),
    "Tabel 3.3 hanya menunjukkan ilustrasi alokasi": (
        "Tabel 3.3 menunjukkan hasil group-based split aktual dengan seed 42. "
        "Komposisinya adalah 1.119 citra train (70,69%), 252 citra validation "
        "(15,92%), dan 212 citra test (13,39%). Setiap source_group_id hanya "
        "muncul pada satu subset. Daftar nama file dan split disimpan pada "
        "manifest final, sehingga pembagian tidak berubah tanpa jejak versi."
    ),
    "Implementasi direncanakan dengan Python, TensorFlow/Keras, scikit-learn, dan Pillow/OpenCV.": (
        "Implementasi telah disiapkan dengan Python 3.13, TensorFlow/Keras 2.20, "
        "Pillow, PyYAML, dan Matplotlib. Smoke test pada tiga backbone berhasil "
        "menguji decoder citra, augmentasi, ukuran input, prediksi dua kelas, "
        "dan satu langkah gradien; smoke test fine-tuning juga berhasil pada "
        "ketiganya. Validasi ini membuktikan kesiapan teknis pipeline, bukan hasil "
        "eksperimen penelitian. Artefak reproduksi minimum mencakup versi pustaka, "
        "spesifikasi perangkat, manifest beserta hash/label/group ID/split, seed, "
        "konfigurasi preprocessing dan augmentasi, definisi layer terbuka, "
        "learning rate, jumlah epoch, checkpoint, dan skrip evaluasi. GPU atau "
        "platform komputasi penelitian belum diposisikan sebagai hasil sebelum "
        "spesifikasinya dikonfirmasi."
    ),
    "Luaran minimal: (a) manifest dan distribusi aktual dataset;": (
        "Luaran minimum: (a) manifest dan distribusi aktual dataset; (b) panduan "
        "label dua kelas dan bukti audit; (c) skrip pelatihan serta konfigurasi; "
        "(d) tabel perbandingan model, confusion matrix, dan analisis kesalahan; "
        "(e) naskah hasil. Per 22 November 2026, butir (a), bukti audit untuk "
        "butir (b), dan infrastruktur skrip untuk butir (c) telah tersedia. "
        "Hasil model, tabel perbandingan, dan Bab IV–V tetap menunggu pelatihan "
        "penelitian penuh serta keputusan pembimbing."
    ),
    "Sebelum pelaksanaan eksperimen, peneliti harus menyelesaikan audit berkas": (
        "Audit berkas, penentuan grup untuk mencegah kebocoran, dan pembekuan "
        "manifest split telah selesai pada 22 November 2026. Contoh visual dari "
        "masing-masing kelas telah dimasukkan bersama atribusi CC BY 4.0. "
        "Keterbatasan utama tetap ada: metadata foto asal/daun/tanaman tidak "
        "tersedia, audit tidak memvalidasi diagnosis biologis label, dan tidak "
        "ada uji eksternal. Kesesuaian istilah “penyakit” pada judul dengan "
        "target klasifikasi biner “sehat–sakit” tetap memerlukan arahan pembimbing "
        "agar cakupan klaim tidak melampaui informasi label."
    ),
}


def replace_paragraphs(document: Document) -> list[str]:
    replaced: list[str] = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        for prefix, replacement in REPLACEMENTS.items():
            if text.startswith(prefix):
                paragraph.text = replacement
                replaced.append(prefix)
                break
    return replaced


def update_tables(document: Document) -> None:
    tables = document.tables
    tables[0].cell(3, 4).text = (
        "Dataset sumber; audit berkas 22 Nov 2026 memverifikasi 684 sehat dan 899 sakit"
    )

    tables[1].cell(1, 3).text = (
        "Jumlah aktual terverifikasi; 684 file valid pada audit 22 Nov 2026"
    )
    tables[1].cell(2, 3).text = (
        "Jumlah aktual terverifikasi; 899 file valid pada audit 22 Nov 2026"
    )
    tables[1].cell(3, 3).text = (
        "1.583 file JPG valid; 0 file rusak dan 0 duplikat persis"
    )

    split_values = (
        ("478", "102", "104", "684"),
        ("641", "150", "108", "899"),
        ("1.119", "252", "212", "1.583"),
    )
    for row_index, values in enumerate(split_values, start=1):
        for column_index, value in enumerate(values, start=1):
            tables[3].cell(row_index, column_index).text = value

    tables[3].rows[0].cells[1].text = "Train (70,69%)"
    tables[3].rows[0].cells[2].text = "Validation (15,92%)"
    tables[3].rows[0].cells[3].text = "Test (13,39%)"


def insert_attributed_figure(document: Document, image_path: Path) -> None:
    caption = "Gambar 3.1 Contoh citra kelas Sehat dan Sakit dari dataset sumber"
    if any(paragraph.text.strip() == caption for paragraph in document.paragraphs):
        return
    heading = next(
        paragraph
        for paragraph in document.paragraphs
        if paragraph.text.strip().startswith("3.3 Definisi Operasional")
    )
    image_paragraph = heading.insert_paragraph_before()
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.add_run().add_picture(str(image_path), width=Inches(6.4))

    caption_paragraph = heading.insert_paragraph_before(caption)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if "CaptionSmall" in [style.name for style in document.styles]:
        caption_paragraph.style = document.styles["CaptionSmall"]

    attribution_paragraph = heading.insert_paragraph_before(
        "Sumber: Rahmanto, Julianto, dan Rusadi Arrahimi (2025), Image Dataset of "
        "Oil Palm Leaf Diseases, Mendeley Data V1, DOI 10.17632/cp65skff89.1; "
        "lisensi CC BY 4.0. Contact sheet disusun dari citra sumber tanpa perubahan "
        "piksel pada sampel individual."
    )
    attribution_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for run in attribution_paragraph.runs:
        run.italic = True
        run.font.size = Pt(9)


def update_captions(document: Document) -> None:
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text == "Tabel 3.1 Distribusi awal dataset menurut repositori":
            paragraph.text = "Tabel 3.1 Distribusi dataset hasil audit arsip V1"
        elif text == "Tabel 3.3 Ilustrasi alokasi numerik sebelum audit dan pembentukan kelompok":
            paragraph.text = "Tabel 3.3 Distribusi final group-based split hasil audit"
        elif text == "Gambar 3.1 Tahapan eksperimen (rancangan peneliti, 2026)":
            paragraph.text = "Gambar 3.2 Tahapan eksperimen (rancangan peneliti, 2026)"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Update the thesis proposal with verified dataset audit evidence."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("proposal/Salinan DRAFT PROPOSAL TESIS.docx"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(
            "proposal/Salinan DRAFT PROPOSAL TESIS - Audit 22 Nov 2026.docx"
        ),
    )
    parser.add_argument(
        "--figure",
        type=Path,
        default=Path(
            "reports/figures/proposal_samples/proposal_samples_healthy_diseased.jpg"
        ),
    )
    args = parser.parse_args()
    if not args.input.is_file():
        raise FileNotFoundError(args.input)
    if not args.figure.is_file():
        raise FileNotFoundError(args.figure)

    document = Document(args.input)
    replaced = replace_paragraphs(document)
    update_tables(document)
    insert_attributed_figure(document, args.figure)
    update_captions(document)
    if len(replaced) != len(REPLACEMENTS):
        missing = set(REPLACEMENTS) - set(replaced)
        raise ValueError(f"Could not update all target paragraphs: {sorted(missing)}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    document.save(args.output)
    print(
        {
            "input": str(args.input.resolve()),
            "output": str(args.output.resolve()),
            "paragraph_replacements": len(replaced),
            "tables": len(document.tables),
            "inline_shapes": len(document.inline_shapes),
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
