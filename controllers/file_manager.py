import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


class FileManager:
    @staticmethod
    def pastikan_folder_ada(folder):
        if not os.path.exists(folder):
            os.makedirs(folder)

    @staticmethod
    def export_excel(
        nama_file, nama_sheet, header, rows, folder="exports"
    ):
        FileManager.pastikan_folder_ada(folder)
        path = os.path.join(folder, nama_file)

        wb = Workbook()
        ws = wb.active
        ws.title = nama_sheet

        # Tulis header & beri styling dasar
        ws.append(header)
        header_fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid",
        )
        header_font = Font(bold=True, color="FFFFFF")

        for col_idx in range(1, len(header) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center", vertical="center"
            )

        # Tulis seluruh baris data
        for row in rows:
            ws.append(row)

        # Sesuaikan lebar kolom otomatis agar tidak terpotong
        for col in ws.columns:
            max_length = 0
            col_letter = col[0].column_letter
            for cell in col:
                val = (
                    str(cell.value)
                    if cell.value is not None
                    else ""
                )
                if len(val) > max_length:
                    max_length = len(val)
            ws.column_dimensions[
                col_letter
            ].width = max_length + 4

        wb.save(path)
        return path