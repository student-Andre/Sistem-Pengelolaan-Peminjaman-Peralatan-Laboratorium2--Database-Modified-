from datetime import datetime, timedelta
from models.detail_peminjaman import DetailPeminjaman


class TransaksiPeminjaman:
    def __init__(
        self, id_transaksi, mahasiswa, durasi_hari=7
    ):
        self.__id_transaksi = id_transaksi
        self.__mahasiswa = mahasiswa
        self.__daftar_detail = []
        self.__tgl_pinjam = datetime.now()
        self.__durasi_hari = durasi_hari
        self.__batas_kembali = self.hitung_batas_kembali()
        self.__status_transaksi = "dipinjam"

    @property
    def id_transaksi(self):
        return self.__id_transaksi

    @property
    def mahasiswa(self):
        return self.__mahasiswa

    @property
    def daftar_detail(self):
        return self.__daftar_detail

    @property
    def durasi_hari(self):
        return self.__durasi_hari

    @property
    def tgl_pinjam(self):
        return self.__tgl_pinjam

    @tgl_pinjam.setter
    def tgl_pinjam(self, value):
        if isinstance(value, str):
            self.__tgl_pinjam = datetime.strptime(
                value, "%Y-%m-%d %H:%M:%S"
            )
        else:
            self.__tgl_pinjam = value

    @property
    def batas_kembali(self):
        return self.__batas_kembali

    @batas_kembali.setter
    def batas_kembali(self, value):
        if isinstance(value, str):
            self.__batas_kembali = datetime.strptime(
                value, "%Y-%m-%d %H:%M:%S"
            )
        else:
            self.__batas_kembali = value

    @property
    def status_transaksi(self):
        return self.__status_transaksi

    @status_transaksi.setter
    def status_transaksi(self, value):
        self.__status_transaksi = value

    def hitung_batas_kembali(self):
        return self.__tgl_pinjam + timedelta(
            days=self.__durasi_hari
        )

    def tambah_detail(self, alat, jumlah):
        if not alat.is_tersedia(jumlah):
            return False
        detail = DetailPeminjaman(alat, jumlah)
        self.__daftar_detail.append(detail)
        alat.update_stok(jumlah, "pinjam")
        return True

    def tambah_detail_muat(
        self,
        alat,
        jumlah,
        status_det,
        kondisi,
        tgl_kmb,
        jumlah_dikembalikan=0,
    ):
        """Memuat detail transaksi dari MySQL tanpa mengubah stok alat lagi."""
        detail = DetailPeminjaman(alat, jumlah)
        detail.muat_data_db(
            jumlah_dikembalikan,
            status_det,
            kondisi,
            tgl_kmb,
        )
        self.__daftar_detail.append(detail)

    def update_status_transaksi(self):
        lunas = True
        for d in self.__daftar_detail:
            if not d.is_lunas():
                lunas = False
        if lunas:
            self.__status_transaksi = "selesai"
        else:
            self.__status_transaksi = "dipinjam"
        return self.__status_transaksi
