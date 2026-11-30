import mysql.connector
from mysql.connector import Error


class DatabaseManager:
    # Konfigurasi koneksi database MySQL (sesuaikan dengan pengaturan lokal Anda)
    DB_CONFIG = {
        "host": "localhost",
        "port": 3306,
        "user": "root",
        "password": "",
        "database": "peminjaman_alat_lab",
        "charset": "utf8mb4",
        "autocommit": False,
    }

    @classmethod
    def get_connection(cls):
        """Membuat dan mengembalikan objek koneksi baru ke MySQL."""
        try:
            conn = mysql.connector.connect(**cls.DB_CONFIG)
            return conn
        except Error as e:
            print(
                f"[X] Gagal terhubung ke database MySQL: {e}"
            )
            raise

    @classmethod
    def test_connection(cls):
        """Mengecek apakah koneksi ke database berhasil."""
        conn = None
        try:
            conn = cls.get_connection()
            if conn.is_connected():
                return True
            return False
        except Error:
            return False
        finally:
            if conn and conn.is_connected():
                conn.close()
