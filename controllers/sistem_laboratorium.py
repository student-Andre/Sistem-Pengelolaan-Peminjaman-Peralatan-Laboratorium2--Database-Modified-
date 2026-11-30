from datetime import datetime

from models import (
    Kategori,
    Mahasiswa,
    Peralatan,
    TransaksiPeminjaman,
    LogActivity,
)

from controllers.db_manager import DatabaseManager
from controllers.file_manager import FileManager
from data_dummy import (
    buat_kategori,
    isi_peralatan,
    isi_mahasiswa,
    isi_transaksi,
)


class SistemLaboratorium:
    def __init__(self, daftar_kategori=None):
        self.__data_mahasiswa = {}
        self.__data_peralatan = {}
        self.__data_kategori = {}
        self.__data_transaksi = {}
        self.__logs = []

        # 1. Muat seluruh data yang sudah ada di MySQL
        self.muat_semua_data()

        # 2. Jika database masih kosong, isi data awal dari data_dummy.py
        db_kosong = (
            len(self.__data_kategori) == 0
            and len(self.__data_mahasiswa) == 0
            and len(self.__data_peralatan) == 0
        )

        if db_kosong:
            print(
                "[Info] Database masih kosong. Mengisi data awal dari data_dummy.py..."
            )
            kategori_awal = (
                daftar_kategori
                if daftar_kategori
                else buat_kategori()
            )
            for k in kategori_awal:
                self.tambah_kategori(
                    k.id_kategori, k.nama_kategori
                )

            # Panggil fungsi dummy (otomatis ter-insert ke MySQL via method controller)
            isi_peralatan(self)
            isi_mahasiswa(self)
            isi_transaksi(self)

            self.catat_log(
                "Sistem diinisialisasi dengan data dummy awal ke database SQL."
            )
            print(
                "[Info] Data awal (Mahasiswa, Kategori, Alat, Transaksi, Detail) berhasil disimpan permanen ke MySQL!"
            )
        else:
            if daftar_kategori:
                for k in daftar_kategori:
                    if (
                        k.id_kategori
                        not in self.__data_kategori
                    ):
                        self.tambah_kategori(
                            k.id_kategori, k.nama_kategori
                        )

    @property
    def data_mahasiswa(self):
        return self.__data_mahasiswa

    @property
    def data_kategori(self):
        return self.__data_kategori

    @property
    def data_peralatan(self):
        return self.__data_peralatan

    @property
    def data_transaksi(self):
        return self.__data_transaksi

    @property
    def logs(self):
        return self.__logs

    def muat_semua_data(self):
        """Memuat seluruh data dari database MySQL ke dalam memori aplikasi."""
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # 1. Muat Data Mahasiswa
            cursor.execute("SELECT * FROM mahasiswa")
            for row in cursor.fetchall():
                status_aktif = (
                    row["status_aktif"] == "aktif"
                )
                self.__data_mahasiswa[row["nim"]] = (
                    Mahasiswa(
                        row["nim"],
                        row["nama"],
                        row["no_hp"],
                        status_aktif,
                    )
                )

            # 2. Muat Data Kategori
            cursor.execute("SELECT * FROM kategori")
            for row in cursor.fetchall():
                self.__data_kategori[row["id_kategori"]] = (
                    Kategori(
                        row["id_kategori"],
                        row["nama_kategori"],
                    )
                )

            # 3. Muat Data Alat (termasuk stok_tersedia & kondisi rusak)
            cursor.execute("SELECT * FROM alat")
            for row in cursor.fetchall():
                kategori = self.__data_kategori.get(
                    row["id_kategori"]
                )
                if kategori:
                    self.__data_peralatan[
                        row["kode_alat"]
                    ] = Peralatan(
                        kode_alat=row["kode_alat"],
                        nama_alat=row["nama_alat"],
                        kategori=kategori,
                        stok_total=row["stok_total"],
                        stok_tersedia=row["stok_tersedia"],
                        jumlah_rusak_ringan=row.get(
                            "jumlah_rusak_ringan", 0
                        ),
                        jumlah_rusak_berat=row.get(
                            "jumlah_rusak_berat", 0
                        ),
                    )

            # 4. Muat Data Transaksi Peminjaman
            cursor.execute(
                "SELECT * FROM transaksi_peminjaman"
            )
            for row in cursor.fetchall():
                mhs = self.__data_mahasiswa.get(row["nim"])
                if mhs:
                    transaksi = TransaksiPeminjaman(
                        row["id_transaksi"],
                        mhs,
                        row["durasi_hari"],
                    )
                    transaksi.tgl_pinjam = row["tgl_pinjam"]
                    transaksi.batas_kembali = row[
                        "batas_kembali"
                    ]
                    transaksi.status_transaksi = row[
                        "status_transaksi"
                    ]
                    self.__data_transaksi[
                        row["id_transaksi"]
                    ] = transaksi

            # 5. Muat Data Detail Peminjaman
            cursor.execute(
                "SELECT * FROM detail_peminjaman ORDER BY id_detail ASC"
            )
            for row in cursor.fetchall():
                transaksi = self.__data_transaksi.get(
                    row["id_transaksi"]
                )
                alat = self.__data_peralatan.get(
                    row["kode_alat"]
                )
                if transaksi and alat:
                    transaksi.tambah_detail_muat(
                        alat=alat,
                        jumlah=row["jumlah"],
                        status_det=row["status_detail"],
                        kondisi=row["kondisi_kembali"],
                        tgl_kmb=row["tgl_kembali"],
                        jumlah_dikembalikan=row[
                            "jumlah_dikembalikan"
                        ],
                    )

            # 6. Muat Log Activity
            cursor.execute(
                "SELECT * FROM log_activity ORDER BY id_log ASC"
            )
            for row in cursor.fetchall():
                log_obj = LogActivity(row["aktivitas"])
                if hasattr(log_obj, "waktu"):
                    log_obj.waktu = row["waktu"]
                self.__logs.append(log_obj)

        finally:
            cursor.close()
            conn.close()

    # =========================================================================
    # CRUD MAHASISWA
    # =========================================================================
    def tambah_mahasiswa(self, nim, nama, no_hp):
        if nim in self.__data_mahasiswa:
            print("[X]  NIM sudah terdaftar")
            return False

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            sql = """
                INSERT INTO mahasiswa (nim, nama, no_hp, status_aktif)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql, (nim, nama, no_hp, "aktif"))
            conn.commit()

            self.__data_mahasiswa[nim] = Mahasiswa(
                nim, nama, no_hp, True
            )
            self.catat_log(
                f"Tambah mahasiswa {nama} ({nim})"
            )
            return True
        except Exception as e:
            conn.rollback()
            print(f"[X]  Gagal menambah mahasiswa: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def hapus_mahasiswa(self, nim):
        if nim not in self.__data_mahasiswa:
            return False
        for trx in self.__data_transaksi.values():
            if (
                trx.mahasiswa.nim == nim
                and trx.status_transaksi == "dipinjam"
            ):
                print(
                    "[X]  Mahasiswa masih punya peminjaman yang belum selesai"
                )
                return False

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM mahasiswa WHERE nim = %s",
                (nim,),
            )
            conn.commit()

            nama = self.__data_mahasiswa[nim].nama
            del self.__data_mahasiswa[nim]
            self.catat_log(
                f"Hapus mahasiswa {nama} ({nim})"
            )
            return True
        except Exception as e:
            conn.rollback()
            print(
                f"[X]  Gagal menghapus mahasiswa (masih memiliki riwayat transaksi): {e}"
            )
            return False
        finally:
            cursor.close()
            conn.close()

    def edit_mahasiswa(self, nim, nama_baru, no_hp_baru):
        mhs = self.__data_mahasiswa.get(nim)
        if mhs is None:
            print("[X]  NIM tidak ditemukan")
            return False

        nama_final = nama_baru if nama_baru else mhs.nama
        hp_final = no_hp_baru if no_hp_baru else mhs.no_hp

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            sql = "UPDATE mahasiswa SET nama = %s, no_hp = %s WHERE nim = %s"
            cursor.execute(sql, (nama_final, hp_final, nim))
            conn.commit()

            if nama_baru:
                mhs.set_nama(nama_baru)
            if no_hp_baru:
                mhs.set_no_hp(no_hp_baru)

            self.catat_log(
                f"Edit mahasiswa {mhs.nama} ({nim})"
            )
            return True
        except Exception as e:
            conn.rollback()
            print(f"[X]  Gagal mengedit mahasiswa: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def cari_mahasiswa(self, keyword):
        keyword = keyword.lower()
        hasil = []
        for mhs in self.data_mahasiswa.values():
            if (
                keyword in mhs.nim.lower()
                or keyword in mhs.nama.lower()
                or keyword in mhs.no_hp.lower()
            ):
                hasil.append(mhs)
        return hasil

    # =========================================================================
    # CRUD KATEGORI
    # =========================================================================
    def tambah_kategori(self, id_kategori, nama):
        if id_kategori in self.__data_kategori:
            print("[X]  ID kategori sudah ada")
            return False
        for k in self.__data_kategori.values():
            if k.nama_kategori.lower() == nama.lower():
                print("[X]  Nama kategori sudah ada")
                return False

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO kategori (id_kategori, nama_kategori) VALUES (%s, %s)"
            cursor.execute(sql, (id_kategori, nama))
            conn.commit()

            self.__data_kategori[id_kategori] = Kategori(
                id_kategori, nama
            )
            self.catat_log(
                f"Tambah kategori {nama} ({id_kategori})"
            )
            return True
        except Exception as e:
            conn.rollback()
            print(f"[X]  Gagal menambah kategori: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def edit_kategori(self, id_kategori, nama_baru):
        kategori = self.__data_kategori.get(id_kategori)
        if kategori is None:
            print("[X]  Kategori tidak ditemukan")
            return False
        for k in self.__data_kategori.values():
            if (
                k is not kategori
                and k.nama_kategori.lower()
                == nama_baru.lower()
            ):
                print("[X]  Nama kategori sudah ada")
                return False

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            sql = "UPDATE kategori SET nama_kategori = %s WHERE id_kategori = %s"
            cursor.execute(sql, (nama_baru, id_kategori))
            conn.commit()

            lama = kategori.nama_kategori
            kategori.set_nama(nama_baru)
            self.catat_log(
                f"Edit kategori {id_kategori}: {lama} menjadi {nama_baru}"
            )
            return True
        except Exception as e:
            conn.rollback()
            print(f"[X]  Gagal mengedit kategori: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def hapus_kategori(self, id_kategori):
        kategori = self.__data_kategori.get(id_kategori)
        if kategori is None:
            return False
        for alat in self.__data_peralatan.values():
            if alat.kategori.id_kategori == id_kategori:
                print(
                    "[X]  Kategori masih dipakai oleh alat "
                    + alat.nama_alat
                )
                return False

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM kategori WHERE id_kategori = %s",
                (id_kategori,),
            )
            conn.commit()

            del self.__data_kategori[id_kategori]
            self.catat_log(
                f"Hapus kategori {kategori.nama_kategori} ({id_kategori})"
            )
            return True
        except Exception as e:
            conn.rollback()
            print(f"[X]  Gagal menghapus kategori: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    # =========================================================================
    # CRUD PERALATAN
    # =========================================================================
    def tambah_alat(self, kode, nama, id_kategori, stok):
        if id_kategori not in self.__data_kategori:
            print("[X]  Kategori tidak ditemukan")
            return False
        if kode in self.__data_peralatan:
            print("[X]  Kode alat sudah ada")
            return False

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            sql = """
                INSERT INTO alat
                (kode_alat, nama_alat, id_kategori, stok_total, stok_tersedia, jumlah_rusak_ringan, jumlah_rusak_berat)
                VALUES (%s, %s, %s, %s, %s, 0, 0)
            """
            cursor.execute(
                sql, (kode, nama, id_kategori, stok, stok)
            )
            conn.commit()

            kategori = self.__data_kategori[id_kategori]
            self.__data_peralatan[kode] = Peralatan(
                kode, nama, kategori, stok
            )
            self.catat_log(
                f"Tambah alat {nama} ({kode}) stok {stok}"
            )
            return True
        except Exception as e:
            conn.rollback()
            print(f"[X]  Gagal menambah alat: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def edit_alat(
        self, kode, nama_baru, id_kategori_baru, stok_baru
    ):
        alat = self.__data_peralatan.get(kode)
        if alat is None:
            print("[X]  Kode alat tidak ditemukan")
            return False
        kategori = None
        if id_kategori_baru:
            kategori = self.__data_kategori.get(
                id_kategori_baru
            )
            if kategori is None:
                print("[X]  Kategori tidak ditemukan")
                return False

        stok_total_lama = alat.stok_total
        stok_tersedia_lama = alat.stok_tersedia

        if (
            stok_baru is not None
            and not alat.set_stok_total(stok_baru)
        ):
            print(
                "[X]  Stok total baru lebih kecil dari jumlah alat yang sedang dipinjam"
            )
            return False

        nama_final = (
            nama_baru if nama_baru else alat.nama_alat
        )
        kat_final = (
            kategori.id_kategori
            if kategori is not None
            else alat.kategori.id_kategori
        )

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            sql = """
                UPDATE alat
                SET nama_alat = %s, id_kategori = %s, stok_total = %s, stok_tersedia = %s
                WHERE kode_alat = %s
            """
            cursor.execute(
                sql,
                (
                    nama_final,
                    kat_final,
                    alat.stok_total,
                    alat.stok_tersedia,
                    kode,
                ),
            )
            conn.commit()

            if nama_baru:
                alat.set_nama(nama_baru)
            if kategori is not None:
                alat.set_kategori(kategori)

            self.catat_log(
                f"Edit alat {alat.nama_alat} ({kode})"
            )
            return True
        except Exception as e:
            conn.rollback()
            alat.set_stok_total(stok_total_lama)
            alat.stok_tersedia = stok_tersedia_lama
            print(f"[X]  Gagal mengedit alat: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    def hapus_alat(self, kode):
        if kode not in self.__data_peralatan:
            return False
        for trx in self.__data_transaksi.values():
            if trx.status_transaksi == "dipinjam":
                for detail in trx.daftar_detail:
                    if detail.alat.kode_alat == kode:
                        print(
                            "[X]  Alat masih ada di peminjaman yang belum selesai"
                        )
                        return False

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM alat WHERE kode_alat = %s",
                (kode,),
            )
            conn.commit()

            nama = self.__data_peralatan[kode].nama_alat
            del self.__data_peralatan[kode]
            self.catat_log(f"Hapus alat {nama} ({kode})")
            return True
        except Exception as e:
            conn.rollback()
            print(
                f"[X]  Gagal menghapus alat (masih terhubung di riwayat transaksi): {e}"
            )
            return False
        finally:
            cursor.close()
            conn.close()

    def cari_alat_fleksibel(self, keyword):
        keyword = keyword.lower()
        hasil = []
        for alat in self.__data_peralatan.values():
            if (
                keyword in alat.nama_alat.lower()
                or keyword in alat.kode_alat.lower()
                or keyword
                in alat.kategori.nama_kategori.lower()
            ):
                hasil.append(alat)
        return hasil

    # =========================================================================
    # TRANSAKSI PEMINJAMAN & PENGEMBALIAN
    # =========================================================================
    def buat_transaksi(
        self, nim, list_alat_pinjam, durasi_hari=7
    ):
        mhs = self.__data_mahasiswa.get(nim)
        if mhs is None or not mhs.is_aktif():
            print(
                "[X]  Mahasiswa tidak ditemukan atau tidak aktif"
            )
            return None
        if len(list_alat_pinjam) == 0:
            print("[X]  Alat yang dipinjam masih kosong")
            return None

        for kode, jumlah in list_alat_pinjam.items():
            alat = self.__data_peralatan.get(kode)
            if alat is None or not alat.is_tersedia(jumlah):
                print(f"[X]  Alat {kode} tidak tersedia")
                return None

        id_trx = "TRX" + str(
            len(self.__data_transaksi) + 1
        ).zfill(3)

        transaksi = TransaksiPeminjaman(
            id_trx, mhs, durasi_hari
        )
        for kode, jumlah in list_alat_pinjam.items():
            transaksi.tambah_detail(
                self.__data_peralatan[kode], jumlah
            )

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            # 1. Insert Header Transaksi (objek datetime langsung diterima mysql-connector)
            sql_trx = """
                INSERT INTO transaksi_peminjaman
                (id_transaksi, nim, tgl_pinjam, durasi_hari, batas_kembali, status_transaksi)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                sql_trx,
                (
                    id_trx,
                    nim,
                    transaksi.tgl_pinjam,
                    transaksi.durasi_hari,
                    transaksi.batas_kembali,
                    transaksi.status_transaksi,
                ),
            )

            # 2. Insert Detail Peminjaman & Update Stok Tersedia Alat
            sql_det = """
                INSERT INTO detail_peminjaman
                (id_transaksi, kode_alat, jumlah, jumlah_dikembalikan, status_detail, kondisi_kembali, tgl_kembali)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            sql_upd_alat = """
                UPDATE alat SET stok_tersedia = %s WHERE kode_alat = %s
            """

            for detail in transaksi.daftar_detail:
                alat = detail.alat
                cursor.execute(
                    sql_det,
                    (
                        id_trx,
                        alat.kode_alat,
                        detail.jumlah_pinjam,
                        detail.jumlah_dikembalikan,
                        detail.status,
                        None,
                        None,
                    ),
                )
                cursor.execute(
                    sql_upd_alat,
                    (alat.stok_tersedia, alat.kode_alat),
                )

            conn.commit()
            self.__data_transaksi[id_trx] = transaksi
            self.catat_log(
                f"Transaksi {id_trx} dibuat oleh {mhs.nama} (Durasi: {durasi_hari} hari)"
            )
            return transaksi

        except Exception as e:
            conn.rollback()
            # Kembalikan stok di memori jika transaksi DB gagal
            for detail in transaksi.daftar_detail:
                detail.alat.update_stok(
                    detail.jumlah_pinjam, "baik"
                )
            print(f"[X]  Gagal membuat transaksi: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    def cari_transaksi(self, keyword):
        keyword = keyword.lower()
        hasil = []
        for trx in self.data_transaksi.values():
            if (
                keyword in trx.id_transaksi.lower()
                or keyword in trx.mahasiswa.nim.lower()
                or keyword in trx.mahasiswa.nama.lower()
            ):
                hasil.append(trx)
        return hasil

    def proses_pengembalian(
        self, id_transaksi, kode_alat, jumlah, kondisi
    ):
        transaksi = self.__data_transaksi.get(id_transaksi)
        if transaksi is None:
            return False

        for detail in transaksi.daftar_detail:
            if detail.alat.kode_alat == kode_alat:
                waktu_kembali = datetime.now()
                berhasil = detail.proses_pengembalian(
                    jumlah, kondisi, waktu_kembali
                )
                if berhasil:
                    status_trx = (
                        transaksi.update_status_transaksi()
                    )
                    alat = detail.alat

                    conn = DatabaseManager.get_connection()
                    cursor = conn.cursor()
                    try:
                        # 1. Update detail_peminjaman
                        sql_det = """
                            UPDATE detail_peminjaman
                            SET jumlah_dikembalikan = %s,
                                status_detail = %s,
                                kondisi_kembali = %s,
                                tgl_kembali = %s
                            WHERE id_transaksi = %s AND kode_alat = %s
                        """
                        cursor.execute(
                            sql_det,
                            (
                                detail.jumlah_dikembalikan,
                                detail.status,
                                detail.kondisi_kembali,
                                detail.tanggal_kembali,
                                id_transaksi,
                                kode_alat,
                            ),
                        )

                        # 2. Update status transaksi_peminjaman
                        sql_trx = """
                            UPDATE transaksi_peminjaman
                            SET status_transaksi = %s
                            WHERE id_transaksi = %s
                        """
                        cursor.execute(
                            sql_trx,
                            (status_trx, id_transaksi),
                        )

                        # 3. Update stok_tersedia & jumlah kondisi rusak di tabel alat
                        sql_alat = """
                            UPDATE alat
                            SET stok_tersedia = %s,
                                jumlah_rusak_ringan = %s,
                                jumlah_rusak_berat = %s
                            WHERE kode_alat = %s
                        """
                        cursor.execute(
                            sql_alat,
                            (
                                alat.stok_tersedia,
                                alat.jumlah_rusak_ringan,
                                alat.jumlah_rusak_berat,
                                kode_alat,
                            ),
                        )

                        conn.commit()
                        self.catat_log(
                            f"{id_transaksi}: {kode_alat} x{jumlah} kembali ({kondisi}), status {status_trx}"
                        )
                    except Exception as e:
                        conn.rollback()
                        print(
                            f"[X]  Gagal memperbarui pengembalian ke database: {e}"
                        )
                        return False
                    finally:
                        cursor.close()
                        conn.close()

                return berhasil
        return False

    # =========================================================================
    # STATISTIK, EXPORT & LOGGING
    # =========================================================================
    def get_statistik_peminjaman(self):
        trx_aktif = 0
        trx_selesai = 0
        for trx in self.data_transaksi.values():
            if trx.status_transaksi.lower() == "dipinjam":
                trx_aktif += 1
            elif trx.status_transaksi.lower() == "selesai":
                trx_selesai += 1

        frekuensi_alat = {}
        for trx in self.data_transaksi.values():
            for d in trx.daftar_detail:
                kode_alat = d.alat.kode_alat
                nama_alat = d.alat.nama_alat
                jumlah = d.jumlah_pinjam
                if kode_alat not in frekuensi_alat:
                    frekuensi_alat[kode_alat] = {
                        "nama": nama_alat,
                        "total": 0,
                    }
                frekuensi_alat[kode_alat]["total"] += jumlah

        alat_terlaris = sorted(
            frekuensi_alat.values(),
            key=lambda x: x["total"],
            reverse=True,
        )

        frekuensi_mhs = {}
        for trx in self.data_transaksi.values():
            nim = trx.mahasiswa.nim
            nama = trx.mahasiswa.nama
            if nim not in frekuensi_mhs:
                frekuensi_mhs[nim] = {
                    "nama": nama,
                    "nim": nim,
                    "total_trx": 0,
                }
            frekuensi_mhs[nim]["total_trx"] += 1

        mhs_teraktif = sorted(
            frekuensi_mhs.values(),
            key=lambda x: x["total_trx"],
            reverse=True,
        )

        return {
            "trx_aktif": trx_aktif,
            "trx_selesai": trx_selesai,
            "alat_terlaris": alat_terlaris,
            "mhs_teraktif": mhs_teraktif,
        }

    def export_laporan_transaksi_excel(
        self,
        nama_file=None,
        status_transaksi=None,
        nim=None,
        tgl_mulai=None,
        tgl_akhir=None,
    ):
        """Mengekspor data transaksi beserta detail alat ke Excel (.xlsx) dengan filter opsional."""
        if not nama_file:
            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )
            nama_file = (
                f"Laporan_Peminjaman_{timestamp}.xlsx"
            )

        header = [
            "ID Transaksi",
            "NIM",
            "Nama Mahasiswa",
            "Tgl Pinjam",
            "Batas Kembali",
            "Status Transaksi",
            "Kode Alat",
            "Nama Alat",
            "Jumlah Pinjam",
            "Jumlah Kembali",
            "Status Alat",
            "Kondisi Kembali",
            "Tgl Kembali",
        ]

        rows = []
        conn = DatabaseManager.get_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            sql = """
                SELECT 
                    t.id_transaksi,
                    t.nim,
                    m.nama AS nama_mahasiswa,
                    t.tgl_pinjam,
                    t.batas_kembali,
                    t.status_transaksi,
                    d.kode_alat,
                    a.nama_alat,
                    d.jumlah,
                    d.jumlah_dikembalikan,
                    d.status_detail,
                    d.kondisi_kembali,
                    d.tgl_kembali
                FROM transaksi_peminjaman t
                JOIN mahasiswa m ON t.nim = m.nim
                JOIN detail_peminjaman d ON t.id_transaksi = d.id_transaksi
                JOIN alat a ON d.kode_alat = a.kode_alat
                WHERE 1=1
            """
            params = []

            if status_transaksi in ("dipinjam", "selesai"):
                sql += " AND t.status_transaksi = %s"
                params.append(status_transaksi)

            if nim:
                sql += " AND t.nim = %s"
                params.append(nim.strip().upper())

            if tgl_mulai:
                sql += " AND DATE(t.tgl_pinjam) >= %s"
                params.append(tgl_mulai)

            if tgl_akhir:
                sql += " AND DATE(t.tgl_pinjam) <= %s"
                params.append(tgl_akhir)

            sql += " ORDER BY t.tgl_pinjam DESC, t.id_transaksi ASC"

            cursor.execute(sql, tuple(params))
            hasil_query = cursor.fetchall()

            if not hasil_query:
                print(
                    "[i]  Tidak ada data transaksi yang cocok dengan filter."
                )
                return None

            for r in hasil_query:
                tgl_pinjam = (
                    r["tgl_pinjam"].strftime(
                        "%Y-%m-%d %H:%M"
                    )
                    if isinstance(r["tgl_pinjam"], datetime)
                    else str(r["tgl_pinjam"])
                )
                batas_kembali = (
                    r["batas_kembali"].strftime(
                        "%Y-%m-%d %H:%M"
                    )
                    if isinstance(
                        r["batas_kembali"], datetime
                    )
                    else str(r["batas_kembali"])
                )
                tgl_kembali = (
                    r["tgl_kembali"].strftime(
                        "%Y-%m-%d %H:%M"
                    )
                    if isinstance(
                        r["tgl_kembali"], datetime
                    )
                    else (r["tgl_kembali"] or "-")
                )

                rows.append(
                    [
                        r["id_transaksi"],
                        r["nim"],
                        r["nama_mahasiswa"],
                        tgl_pinjam,
                        batas_kembali,
                        r["status_transaksi"],
                        r["kode_alat"],
                        r["nama_alat"],
                        r["jumlah"],
                        r["jumlah_dikembalikan"],
                        r["status_detail"],
                        r["kondisi_kembali"] or "-",
                        tgl_kembali,
                    ]
                )

            path_hasil = FileManager.export_excel(
                nama_file=nama_file,
                nama_sheet="Laporan Peminjaman",
                header=header,
                rows=rows,
            )
            self.catat_log(
                f"Export laporan transaksi ke Excel: {path_hasil}"
            )
            return path_hasil

        except Exception as e:
            print(
                f"[X]  Gagal mengekspor laporan ke Excel: {e}"
            )
            return None
        finally:
            cursor.close()
            conn.close()

    def get_riwayat_peminjaman_mahasiswa(self, kata_kunci):
        """
        Mengambil riwayat peminjaman untuk satu atau banyak mahasiswa
        berdasarkan NIM atau nama (dipisah koma atau spasi, atau berupa list/tuple).
        Mengembalikan dict: {nim: {"mahasiswa": mhs, "transaksi": [trx, ...]}}
        """
        if isinstance(kata_kunci, (list, tuple, set)):
            tokens = [
                str(k).strip().lower()
                for k in kata_kunci
                if str(k).strip()
            ]
        else:
            raw = str(kata_kunci).replace(",", " ")
            tokens = [
                t.strip().lower()
                for t in raw.split()
                if t.strip()
            ]

        if not tokens:
            return {}

        # Cocokkan mahasiswa yang sesuai dengan salah satu token (NIM atau nama)
        mhs_cocok = {}
        for nim, mhs in self.__data_mahasiswa.items():
            nim_low = mhs.nim.lower()
            nama_low = mhs.nama.lower()
            if any(
                tok == nim_low
                or tok in nim_low
                or tok in nama_low
                for tok in tokens
            ):
                mhs_cocok[nim] = mhs

        # Kelompokkan transaksi berdasarkan NIM mahasiswa yang cocok
        hasil = {
            nim: {"mahasiswa": mhs, "transaksi": []}
            for nim, mhs in mhs_cocok.items()
        }

        for trx in self.__data_transaksi.values():
            nim_trx = trx.mahasiswa.nim
            if nim_trx in hasil:
                hasil[nim_trx]["transaksi"].append(trx)

        for nim in hasil:
            hasil[nim]["transaksi"].sort(
                key=lambda t: t.tgl_pinjam, reverse=True
            )

        return hasil

    def catat_log(self, aktivitas):
        """Menambahkan log aktivitas baru dan menyimpannya ke tabel log_activity."""
        log_baru = LogActivity(aktivitas)
        self.__logs.append(log_baru)

        conn = DatabaseManager.get_connection()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO log_activity (waktu, aktivitas) VALUES (%s, %s)"
            cursor.execute(sql, (datetime.now(), aktivitas))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(
                f"[Peringatan] Gagal menyimpan log ke DB: {e}"
            )
        finally:
            cursor.close()
            conn.close()
