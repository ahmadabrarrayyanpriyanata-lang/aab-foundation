from database import initialize_database, get_connection
from ai_client import ask_ai

def run_worker():
    initialize_database()

    # Ambil satu task pending
    with get_connection() as conn:
        task = conn.execute("""
            SELECT * FROM tasks
            WHERE status = 'pending'
            ORDER BY id ASC
            LIMIT 1
        """).fetchone()

        if task is None:
            print("Tidak ada task pending.")
            return

        task_id = task["id"]

        conn.execute("""
            UPDATE tasks
            SET status = 'in_progress'
            WHERE id = ? AND status = 'pending'
        """, (task_id,))

        if conn.total_changes == 0:
            print("Task gagal diklaim.")
            return

    print(f"Memproses task #{task_id}: {task['title']}")


    prompt = f"""
Kamu adalah Research Agent di AAB Foundation.

TUGAS:
Lakukan analisis awal terhadap ide produk digital berikut.

Judul:
{task['title']}

Deskripsi:
{task['description']}

FORMAT LAPORAN:
1. Ringkasan produk
2. Target pengguna
3. Fitur utama
4. Analisis kelayakan (skor 1-5)
5. Monetisasi
6. Risiko
7. Kesimpulan

ATURAN:
- Gunakan bahasa Indonesia.
- Jangan tampilkan proses berpikir internal.
- Jangan mengarang statistik atau hasil survei.
- Jika informasi belum tersedia, nyatakan sebagai asumsi.
- Bedakan estimasi AI dari fakta terverifikasi.
- Buat laporan ringkas dan jelas.
"""

    result = ask_ai(prompt)

    if not result or result.startswith(("API Error:", "Response Error:")):
        with get_connection() as conn:
            conn.execute("""
                UPDATE tasks SET status = 'failed'
                WHERE id = ?
            """, (task_id,))

        print("Task gagal diproses:", result)
        return
    with get_connection() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO task_results (task_id, result)
            VALUES (?, ?)
        """, (task_id, result))

        conn.execute("""
            UPDATE tasks SET status = 'completed'
            WHERE id = ?
        """, (task_id,))

    print("\nHASIL AI:")
    print(result)
    print("\nTask berhasil diselesaikan.")

if __name__ == "__main__":
    run_worker()

