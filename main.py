from controllers import SistemLaboratorium
from data_dummy import buat_kategori, isi_peralatan, isi_mahasiswa, isi_transaksi
from views import jalankan_menu
from controllers.db_manager import DatabaseManager

if not DatabaseManager.test_connection():
    print("[X] Tidak dapat terhubung ke database. Periksa service MySQL Anda.")
    exit(1)

if __name__ == "__main__":
    lab = SistemLaboratorium()
    # isi_peralatan(lab)
    # isi_mahasiswa(lab)
    # isi_transaksi(lab)
    jalankan_menu(lab)