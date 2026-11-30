from datetime import datetime


def _input_tanggal_opsional(label):
    while True:
        nilai = input(
            f"  {label} (YYYY-MM-DD, kosongkan jika tidak ada) : "
        ).strip()
        if nilai == "":
            return None
        try:
            datetime.strptime(nilai, "%Y-%m-%d")
            return nilai
        except ValueError:
            from views.menu import gagal

            gagal(
                "Format tanggal harus YYYY-MM-DD (contoh: 2026-11-01)"
            )


def menu_export_laporan(lab):
    from views.menu import (
        cetak_judul,
        input_teks,
        sukses,
        gagal,
        info,
    )

    cetak_judul("EXPORT LAPORAN TRANSAKSI (.XLSX)")
    print("  Pilih filter data yang ingin di-export:")
    print("    [1] Semua transaksi")
    print("    [2] Transaksi aktif (dipinjam)")
    print("    [3] Transaksi selesai")
    print("    [4] Filter berdasarkan NIM mahasiswa")
    print(
        "    [5] Filter berdasarkan rentang tanggal pinjam"
    )
    print(
        "    [6] Filter kombinasi (Status + NIM + Tanggal)"
    )
    print("    [0] Batal")

    pilih = input("  Pilih : ").strip()
    if pilih == "0":
        info("Export dibatalkan")
        return

    status_trx = None
    nim = None
    tgl_mulai = None
    tgl_akhir = None

    if pilih == "1":
        pass
    elif pilih == "2":
        status_trx = "dipinjam"
    elif pilih == "3":
        status_trx = "selesai"
    elif pilih == "4":
        nim = input_teks("NIM mahasiswa : ").upper()
    elif pilih == "5":
        tgl_mulai = _input_tanggal_opsional("Tanggal mulai")
        tgl_akhir = _input_tanggal_opsional("Tanggal akhir")
    elif pilih == "6":
        print(
            "  Status: [1] Semua  [2] dipinjam  [3] selesai"
        )
        p_st = input("  Pilih status : ").strip()
        if p_st == "2":
            status_trx = "dipinjam"
        elif p_st == "3":
            status_trx = "selesai"

        nim_inp = (
            input(
                "  NIM mahasiswa (kosongkan jika semua) : "
            )
            .strip()
            .upper()
        )
        nim = nim_inp if nim_inp else None
        tgl_mulai = _input_tanggal_opsional("Tanggal mulai")
        tgl_akhir = _input_tanggal_opsional("Tanggal akhir")
    else:
        gagal("Pilihan tidak valid")
        return

    if not hasattr(lab, "export_laporan_transaksi_excel"):
        gagal(
            "Method export_laporan_transaksi_excel belum tersedia di controller"
        )
        return

    path = lab.export_laporan_transaksi_excel(
        status_transaksi=status_trx,
        nim=nim,
        tgl_mulai=tgl_mulai,
        tgl_akhir=tgl_akhir,
    )

    if path:
        sukses(f"Laporan berhasil diekspor ke: {path}")
    else:
        gagal(
            "Laporan tidak dibuat (data kosong atau terjadi kesalahan)"
        )
