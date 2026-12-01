
from database import get_connection
from ai_client import ask_ai


def get_research_result(task_id):
    with get_connection() as conn:
        result = conn.execute(
            """
            SELECT result
            FROM task_results
            WHERE task_id = ?
            """,
            (task_id,)
        ).fetchone()

    if result is None:
        return None

    return result["result"]


def create_product_spec(task_id):
    research = get_research_result(task_id)

    if not research:
        return "Error: Hasil riset tidak ditemukan."

    prompt = f"""
Kamu adalah Product Agent di AAB Foundation.

Tugasmu adalah mengubah laporan Research Agent
menjadi spesifikasi produk digital yang realistis.

LAPORAN RESEARCH AGENT:
{research}

Buat dokumen spesifikasi dengan struktur:

1. Nama Produk
2. Ringkasan Produk
3. Masalah yang Diselesaikan
4. Target Pengguna
5. Fitur Utama
6. Fitur Versi MVP
7. Teknologi yang Dibutuhkan
8. Rencana Pengembangan
9. Model Monetisasi
10. Risiko dan Solusi

Ketentuan:
- Gunakan bahasa Indonesia.
- Prioritaskan MVP sederhana dan murah.
- Jangan mengarang hasil survei atau data pasar.
- Jangan mengklaim keuntungan pasti.
- Pastikan fitur dapat dikembangkan secara bertahap.
- Bedakan fakta, asumsi, dan rekomendasi.
- Berikan hasil akhir saja.
"""

    return ask_ai(prompt)

