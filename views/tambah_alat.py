def menu_tambah_alat(lab):
    from views.menu import (
        cetak_judul,
        tampil_kategori,
        input_teks,
        input_angka,
        sukses,
    )

    cetak_judul("TAMBAH ALAT")
    tampil_kategori(lab)
    kode = input_teks("Kode alat   : ").upper()
    nama = input_teks("Nama alat   : ")
    id_kategori = input_teks("ID kategori : ").upper()
    stok = input_angka("Stok        : ")

    jumlah_awal = len(lab.data_peralatan)
    if lab.tambah_alat(kode, nama, id_kategori, stok):
        if len(lab.data_peralatan) > jumlah_awal:
            sukses(f"Alat {nama} berhasil ditambahkan")