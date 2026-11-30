class Mahasiswa:
    def __init__(self, nim, nama, no_hp, status_aktif=True):
        self.__nim = nim
        self.__nama = nama
        self.__no_hp = no_hp
        self.__status_aktif = status_aktif

    @property
    def nim(self):
        return self.__nim

    @property
    def nama(self):
        return self.__nama

    @property
    def no_hp(self):
        return self.__no_hp

    @property
    def status_aktif(self):
        return self.__status_aktif

    @status_aktif.setter
    def status_aktif(self, status):
        self.__status_aktif = bool(status)

    def is_aktif(self):
        return self.__status_aktif

    def set_status_aktif(self, status):
        self.__status_aktif = bool(status)

    def set_nama(self, nama_baru):
        self.__nama = nama_baru

    def set_no_hp(self, no_hp_baru):
        self.__no_hp = no_hp_baru
