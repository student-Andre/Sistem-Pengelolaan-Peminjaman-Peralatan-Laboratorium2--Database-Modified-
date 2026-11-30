def menu_hapus_mahasiswa(lab):
    from views.menu import cetak_judul, input_teks, gagal, sukses, info

    cetak_judul("HAPUS MAHASISWA")
    nim = input_teks("NIM yang dihapus : ").upper()
    mhs = lab.data_mahasiswa.get(nim)
    if mhs is None:
        gagal("NIM tidak ditemukan")
        return

    konfirmasi = (
        input(
            f"  Yakin hapus mahasiswa {mhs.nama} ({nim})? (y/n) : "
        )
        .strip()
        .lower()
    )
    if konfirmasi != "y":
        info("Penghapusan dibatalkan")
        return

    if lab.hapus_mahasiswa(nim):
        sukses("Mahasiswa berhasil dihapus")