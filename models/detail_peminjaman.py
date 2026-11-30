from datetime import datetime


class DetailPeminjaman:
    def __init__(self, alat, jumlah_pinjam):
        self.__alat = alat
        self.__jumlah_pinjam = jumlah_pinjam
        self.__jumlah_dikembalikan = 0
        self.__kondisi_kembali = "-"
        self.__tanggal_kembali = None

    @property
    def alat(self):
        return self.__alat

    @property
    def jumlah_pinjam(self):
        return self.__jumlah_pinjam

    @property
    def jumlah_dikembalikan(self):
        return self.__jumlah_dikembalikan

    @jumlah_dikembalikan.setter
    def jumlah_dikembalikan(self, value):
        self.__jumlah_dikembalikan = value

    @property
    def kondisi_kembali(self):
        return self.__kondisi_kembali

    @property
    def tanggal_kembali(self):
        return self.__tanggal_kembali

    @property
    def status(self):
        if self.__jumlah_dikembalikan == 0:
            return "dipinjam"
        elif (
            self.__jumlah_dikembalikan
            < self.__jumlah_pinjam
        ):
            return "sebagian"
        return "selesai"

    def muat_data_db(
        self,
        jumlah_dikembalikan,
        status_det,
        kondisi,
        tgl_kmb,
    ):
        """Mengisi state detail peminjaman dari hasil SELECT MySQL."""
        self.__jumlah_dikembalikan = jumlah_dikembalikan
        self.__kondisi_kembali = kondisi if kondisi else "-"
        if tgl_kmb and tgl_kmb != "-":
            if isinstance(tgl_kmb, str):
                self.__tanggal_kembali = datetime.strptime(
                    tgl_kmb, "%Y-%m-%d %H:%M:%S"
                )
            else:
                self.__tanggal_kembali = tgl_kmb
        else:
            self.__tanggal_kembali = None

    def proses_pengembalian(self, jumlah, kondisi, tgl):
        if kondisi not in (
            "baik",
            "rusak_ringan",
            "rusak_berat",
        ):
            return False
        sisa = (
            self.__jumlah_pinjam
            - self.__jumlah_dikembalikan
        )
        if jumlah <= 0 or jumlah > sisa:
            return False

        self.__jumlah_dikembalikan += jumlah
        self.__kondisi_kembali = kondisi
        self.__tanggal_kembali = tgl
        self.__alat.update_stok(jumlah, kondisi)
        return True

    def is_lunas(self):
        return (
            self.__jumlah_dikembalikan
            == self.__jumlah_pinjam
        )
