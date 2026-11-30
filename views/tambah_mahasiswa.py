def menu_tambah_mahasiswa(lab):
    from views.menu import cetak_judul, input_teks, sukses

    cetak_judul("TAMBAH MAHASISWA")
    nim = input_teks("NIM    : ").upper()
    nama = input_teks("Nama   : ")
    no_hp = input_teks("No HP  : ")

    jumlah_awal = len(lab.data_mahasiswa)
    if lab.tambah_mahasiswa(nim, nama, no_hp):
        if len(lab.data_mahasiswa) > jumlah_awal:
            sukses(f"Mahasiswa {nama} berhasil ditambahkan")