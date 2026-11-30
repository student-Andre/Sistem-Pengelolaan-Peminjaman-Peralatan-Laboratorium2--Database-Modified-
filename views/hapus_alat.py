def menu_hapus_alat(lab):
    from views.menu import cetak_judul, input_teks, gagal, sukses, info

    cetak_judul("HAPUS ALAT")
    kode = input_teks("Kode alat yang dihapus : ").upper()
    alat = lab.data_peralatan.get(kode)
    if alat is None:
        gagal("Kode alat tidak ditemukan")
        return

    konfirmasi = (
        input(
            f"  Yakin hapus alat {alat.nama_alat} ({kode})? (y/n) : "
        )
        .strip()
        .lower()
    )
    if konfirmasi != "y":
        info("Penghapusan dibatalkan")
        return

    if lab.hapus_alat(kode):
        sukses("Alat berhasil dihapus")