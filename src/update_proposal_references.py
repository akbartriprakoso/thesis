#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.table import Table


REFERENCES = [
    (
        "Abiyyu, A. N., & Rahardi, M. (2026). Comparison of transfer learning "
        "models MobileNetV3-Large and EfficientNet-B0 for rice leaf disease "
        "classification. Journal of Applied Informatics and Computing, 10(1), "
        "818–828. https://doi.org/10.30871/jaic.v10i1.12033"
    ),
    (
        "Diyanto, N. R., Muhathir, & Fadlisyah. (2026). Enhancing oil palm leaf "
        "disease classification using a pruned SqueezeNet architecture. Journal "
        "of Informatics and Telecommunication Engineering, 9(2), 488–496. "
        "https://doi.org/10.31289/jite.v9i2.16524"
    ),
    (
        "Guntur, G., Arda, A. L., Affandy, A. L., Alam, S., & Matalangi, M. "
        "(2026). Comparative analysis of convolutional neural network, "
        "MobileNetV2, and EfficientNet for tomato leaf disease classification. "
        "Jurnal Teknik Informatika (JUTIF), 7(4), 3792–3804. "
        "https://doi.org/10.52436/1.jutif.2026.7.4.5704"
    ),
    (
        "Muzaki, H. N., & Ifriza, Y. N. (2026). Comparative analysis of "
        "decision-level ensemble voting strategies for tomato leaf disease "
        "classification using EfficientNet-B0 and MobileNetV2. Recursive Journal "
        "of Informatics, 4(2), 82–91. https://doi.org/10.15294/rji.v4i2.61961"
    ),
]


UPDATED_PARAGRAPHS = {
    "Arianda dan Hadiwandra (2025) menggunakan MobileNetV2": (
        "Abiyyu dan Rahardi (2026) membandingkan MobileNetV3-Large dan "
        "EfficientNet-B0 pada citra penyakit daun padi, sedangkan Guntur dkk. "
        "(2026) membandingkan CNN, MobileNetV2, dan EfficientNet-B0 pada daun "
        "tomat. Hasil tersebut tidak dapat dibandingkan secara numerik dengan "
        "studi dua kelas ini karena komposisi objek, kelas, dan dataset berbeda. "
        "Namun, kedua studi memperkuat relevansi arsitektur ringan dan "
        "transfer learning dalam perancangan baseline."
    ),
    "Ong dkk. (2022) menerapkan CNN untuk pengenalan citra daun sawit": (
        "Ong dkk. (2022) menerapkan CNN untuk pengenalan citra daun sawit sehat "
        "dan terinfeksi. Temuan terbaru dari Diyanto, Muhathir, dan Fadlisyah "
        "(2026) menggunakan SqueezeNet terpruning untuk empat kelas penyakit daun "
        "kelapa sawit, sehingga memperluas bukti penerapan jaringan ringan pada "
        "objek kelapa sawit. Tugas empat kelas dan dataset primer pada studi itu "
        "tidak setara langsung dengan tugas biner tesis ini, tetapi relevan untuk "
        "menempatkan kontribusi perbandingan terkontrol EfficientNet."
    ),
    "Barbedo (2018) membahas dampak jumlah dan keragaman data": (
        "Abiyyu dan Rahardi (2026) menunjukkan bahwa penilaian feature "
        "extraction, partial fine-tuning, akurasi, macro-F1, jumlah parameter, "
        "dan waktu inferensi perlu dibahas sebagai dimensi yang terkait pada "
        "klasifikasi penyakit daun padi. Pada tesis ini, ukuran dan keragaman "
        "data dikendalikan melalui manifest rilis, audit, pembagian kelompok, "
        "dan metrik yang sama; perbedaan frekuensi kelas menjadi dasar untuk "
        "menguji pembobotan kelas, bukan bukti bahwa pembobotan akan memperbaiki "
        "kinerja."
    ),
    "CNN mempelajari representasi visual melalui": (
        "CNN mempelajari representasi visual melalui rangkaian operasi "
        "konvolusi, aktivasi, dan agregasi fitur. Penelitian 2026 yang "
        "membandingkan CNN kustom, MobileNetV2, dan EfficientNet-B0 pada "
        "klasifikasi daun tomat menunjukkan pentingnya menguji transfer learning "
        "pada protokol evaluasi yang sama (Guntur dkk., 2026). Karya tersebut "
        "mendukung pemilihan arsitektur sebagai baseline dan model utama, tetapi "
        "tidak menentukan hasil pada dataset sawit tesis ini."
    ),
    "Tan dan Le (2019) menjelaskan desain EfficientNet": (
        "Karya terbaru Guntur dkk. (2026) dan Abiyyu dan Rahardi (2026) "
        "membandingkan EfficientNet dengan arsitektur ringan pada citra penyakit "
        "daun dan melaporkan bahwa pemilihan model perlu mempertimbangkan "
        "performa dan efisiensi secara bersama. Penelitian ini memilih B0 dan B2 "
        "sebagai dua konfigurasi berbeda untuk diuji, bukan karena literatur "
        "sudah membuktikan keduanya terbaik pada daun sawit. Resolusi native B0 "
        "dan B2 berbeda, sehingga hasil ditafsirkan sebagai perbandingan "
        "konfigurasi lengkap, bukan pengaruh satu faktor tunggal."
    ),
    "MobileNetV2 dipilih sebagai baseline yang relevan dengan karya Arianda": (
        "MobileNetV2 dipilih sebagai baseline karena arsitektur ringan ini dapat "
        "dibandingkan dengan EfficientNet dalam protokol dua tahap pelatihan. "
        "Abiyyu dan Rahardi (2026) membandingkan EfficientNet-B0 dengan "
        "MobileNetV3-Large, sedangkan Muzaki dan Ifriza (2026) membandingkan "
        "EfficientNet-B0 dan MobileNetV2 pada daun tomat serta mengevaluasi "
        "macro-F1 dan uji McNemar. Skor penelitian terdahulu tidak dipindahkan "
        "sebagai hasil tesis; perbandingan numerik hanya menggunakan model yang "
        "dilatih pada data, split, dan metrik yang sama."
    ),
    "Macro-F1 menjadi metrik utama untuk pemilihan konfigurasi": (
        "Macro-F1 menjadi metrik utama untuk pemilihan konfigurasi, sedangkan "
        "recall pada kelas Sakit dilaporkan sebagai ukuran kesalahan melewatkan "
        "sampel sakit. Perbedaan performa antar-konfigurasi, confusion matrix, "
        "dan jumlah dukungan setiap kelas wajib disajikan. Muzaki dan Ifriza "
        "(2026) juga menekankan perlunya metrik agregat dan uji inferensial "
        "tertentu sebelum menyatakan perbedaan model; tesis ini hanya menyatakan "
        "signifikansi bila prosedur uji yang sesuai benar-benar dijalankan."
    ),
    "Berdasarkan literatur yang ditinjau, sudah ada penerapan CNN": (
        "Berdasarkan literatur 2022–2026, sudah ada penerapan CNN pada citra daun "
        "sawit (Ong dkk., 2022), metode fitur klasik untuk label sehat/sakit "
        "(Rahmanto dkk., 2024), kompresi SqueezeNet untuk empat kelas daun sawit "
        "(Diyanto dkk., 2026), serta perbandingan EfficientNet dan arsitektur "
        "ringan pada penyakit daun tanaman (Abiyyu & Rahardi, 2026; Guntur dkk., "
        "2026; Muzaki & Ifriza, 2026). Jurnal baru yang ditambahkan berasal dari "
        "jurnal terakreditasi SINTA 2 atau SINTA 3 dan seluruhnya terbit pada "
        "2026. Penelitian tidak mengklaim sebagai penggunaan EfficientNet "
        "pertama pada daun sawit."
    ),
    "Fokus kontribusi yang akan diuji adalah konsistensi protokol": (
        "Fokus kontribusi yang akan diuji adalah konsistensi protokol pembandingan "
        "EfficientNet-B0, EfficientNet-B2, dan MobileNetV2 pada satu rilis "
        "dataset sawit. Literatur terbaru menguatkan relevansi arsitektur "
        "ringan dan tahap fine-tuning, tetapi tidak menghilangkan kebutuhan "
        "protokol audit data serta pembatasan klaim. Kebaruan yang mungkin muncul "
        "terletak pada bukti empiris yang dapat direproduksi—meliputi audit "
        "duplikasi, pembagian kelompok, strategi transfer learning, pembobotan "
        "kelas, serta analisis kesalahan per kelas—bukan pada penciptaan "
        "arsitektur baru. Klaim peningkatan performa atau signifikansi perbedaan "
        "tidak dibuat sebelum eksperimen selesai."
    ),
}


NEW_ROWS = [
    (
        "Diyanto dkk. (2026) — SINTA 3",
        "Daun sawit; SqueezeNet dan pruning L2-norm; empat kelas",
        "JITE 9(2), 488–496; mengevaluasi efek kompresi dan efisiensi model",
        "Dataset primer dan tugas empat kelas berbeda dari tesis",
    ),
    (
        "Abiyyu & Rahardi (2026) — SINTA 3",
        "Daun padi; MobileNetV3-Large dan EfficientNet-B0; frozen dan fine-tuning",
        "JAIC 10(1), 818–828; macro-F1, parameter, dan inference speed",
        "Spesies, kelas, dataset, dan varian MobileNet berbeda",
    ),
    (
        "Guntur dkk. (2026) — SINTA 2",
        "Daun tomat; CNN, MobileNetV2, dan EfficientNet-B0",
        "JUTIF 7(4), 3792–3804; perbandingan transfer learning dan evaluasi per kelas",
        "Tanaman, dataset, dan sepuluh kelas berbeda",
    ),
    (
        "Muzaki & Ifriza (2026) — SINTA 3",
        "Daun tomat; EfficientNet-B0, MobileNetV2, dan decision-level ensemble",
        "RJI 4(2), 82–91; macro-F1, confusion matrix, dan uji McNemar",
        "Fokus ensemble di luar ruang eksperimen utama tesis",
    ),
]


def replace_paragraphs(document: Document) -> list[str]:
    replaced: list[str] = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        for prefix, replacement in UPDATED_PARAGRAPHS.items():
            if text.startswith(prefix):
                paragraph.text = replacement
                replaced.append(prefix)
                break
    return replaced


def add_reference_rows(table: Table) -> None:
    for row in table.rows:
        if "Arianda" in row.cells[1].text:
            table._tbl.remove(row._tr)
            break
    stale_prefixes = (
        "Tan dan Le",
        "Tan & Le",
        "Atila",
        "Too",
        "Barbedo",
        "Picon",
        "Mohanty",
        "Ferentinos",
    )
    for row in list(table.rows):
        if row.cells[1].text.strip().startswith(stale_prefixes):
            table._tbl.remove(row._tr)

    existing = len(table.rows) - 1
    for index, values in enumerate(NEW_ROWS, start=existing + 1):
        cells = table.add_row().cells
        cells[0].text = str(index)
        for column_index, value in enumerate(values, start=1):
            cells[column_index].text = value


def update_reference_list(document: Document) -> None:
    old_entries = {
        "Arianda, H. P., & Hadiwandra, T. Y.",
        "Atila, Ü.",
        "Barbedo, J. G. A.",
        "Ferentinos, K. P.",
        "Mohanty, S. P.",
        "Picon, A.",
        "Tan, M., & Le, Q. V.",
        "Too, E. C.",
    }
    for paragraph in list(document.paragraphs):
        if any(paragraph.text.startswith(prefix) for prefix in old_entries):
            parent = paragraph._element.getparent()
            parent.remove(paragraph._element)

    heading = next(
        paragraph
        for paragraph in document.paragraphs
        if paragraph.text.strip() == "DAFTAR PUSTAKA"
    )
    for reference in REFERENCES:
        reference_paragraph = document.add_paragraph(reference)
        heading._p.addnext(reference_paragraph._p)
        heading = reference_paragraph


def insert_accreditation_note(document: Document) -> None:
    target = next(
        paragraph
        for paragraph in document.paragraphs
        if paragraph.text.strip() == "Tabel 2.1 Penelitian dan sumber utama yang relevan"
    )
    note = (
        "Catatan verifikasi literatur terbaru: status akreditasi jurnal diperiksa "
        "melalui SINTA pada 22 November 2026. JITE berada pada SINTA 3 "
        "(https://sinta.kemdiktisaintek.go.id/journals/profile/4143), JAIC "
        "pada SINTA 3 (profile/4696), JUTIF pada SINTA 2 (profile/8538), dan "
        "Recursive Journal of Informatics pada SINTA 3 (profile/17906). Seluruh "
        "empat referensi empiris baru terbit pada 2026, sehingga memenuhi batas "
        "maksimal empat tahun ke belakang. Referensi Ong (2022), Rahmanto (2024), "
        "dan dataset Rahmanto dkk. (2025) dipertahankan sebagai sumber langsung "
        "lintasan penelitian sawit dan asal data, bukan sebagai klaim akreditasi SINTA."
    )
    target.insert_paragraph_before(note)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Update thesis literature with verified recent SINTA references."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(
            "proposal/Salinan DRAFT PROPOSAL TESIS - Audit 22 Nov 2026.docx"
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(
            "proposal/Salinan DRAFT PROPOSAL TESIS - Audit + Referensi SINTA 22 Nov 2026.docx"
        ),
    )
    args = parser.parse_args()
    if not args.input.is_file():
        raise FileNotFoundError(args.input)

    document = Document(args.input)
    replaced = replace_paragraphs(document)
    add_reference_rows(document.tables[0])
    update_reference_list(document)
    insert_accreditation_note(document)
    if len(replaced) != len(UPDATED_PARAGRAPHS):
        missing = set(UPDATED_PARAGRAPHS) - set(replaced)
        raise ValueError(f"Missing paragraph targets: {sorted(missing)}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    document.save(args.output)
    print(
        {
            "input": str(args.input.resolve()),
            "output": str(args.output.resolve()),
            "paragraph_updates": len(replaced),
            "literature_rows": len(document.tables[0].rows) - 1,
            "new_references": len(REFERENCES),
        }
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
