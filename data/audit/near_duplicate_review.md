# Review Kandidat Duplikasi Dekat

**Tanggal review:** 22 November 2026

Tiga pasangan dari `near_duplicate_candidates.csv` diperiksa secara visual.

| Pasangan | Keputusan | Alasan |
|---|---|---|
| `near_00001` | Pertahankan | Crop/resize dari area daun sangat serupa, tetapi bukan salinan byte; pasangan berada pada satu folder sumber dan akan tetap berada pada subset yang sama. |
| `near_00002` | Pertahankan | Resolusi dan framing berbeda; pasangan berada pada satu folder sumber dan tidak melintasi split. |
| `near_00003` | Pertahankan | Nama foto dan area visual menunjukkan variasi dari foto yang sama atau sangat dekat. Tidak ada bukti untuk mengecualikan seluruh berkas; redundansi dibatasi oleh split berbasis folder sumber. |

Keputusan ini adalah review teknis visual, bukan konfirmasi biologis mengenai identitas daun atau label. Karena `source_group_id` mempertahankan masing-masing pasangan di subset yang sama, tidak ada kebocoran antar-split yang diketahui dari kandidat ini.
