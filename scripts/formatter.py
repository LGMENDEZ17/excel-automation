import pandas as pd
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter

class ExcelFormatter:
    def __init__(self):
        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        self.header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        self.header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
        self.title_font = Font(name="Calibri", bold=True, size=14, color="1F4E79")
        self.alt_fill = PatternFill(start_color="D6E4F0", end_color="D6E4F0", fill_type="solid")

    def aplicar_formato(self, archivo: str, hoja: str = None):
        wb = load_workbook(archivo)
        hojas = [hoja] if hoja else wb.sheetnames

        for nombre_hoja in hojas:
            ws = wb[nombre_hoja]
            self._formatear_hoja(ws)

        wb.save(archivo)
        print(f"Formato aplicado: {archivo}")

    def _formatear_hoja(self, ws):
        ws.sheet_properties.tabColor = "1F4E79"

        for cell in ws[1]:
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = self.thin_border

        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column):
            for i, cell in enumerate(row):
                cell.border = self.thin_border
                cell.alignment = Alignment(horizontal="center", vertical="center")
                if (cell.row % 2 == 0):
                    cell.fill = self.alt_fill

                if isinstance(cell.value, (int, float)):
                    if cell.value >= 1000:
                        cell.number_format = '#,##0.00'
                    elif isinstance(cell.value, float):
                        cell.number_format = '#,##0.00'

        for col_idx in range(1, ws.max_column + 1):
            max_len = 0
            col_letter = get_column_letter(col_idx)
            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=col_idx, max_col=col_idx):
                for cell in row:
                    if cell.value:
                        max_len = max(max_len, len(str(cell.value)))
            ws.column_dimensions[col_letter].width = min(max_len + 3, 40)

        ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"

    def crear_reporte_formateado(self, df: pd.DataFrame, archivo_salida: str, titulo: str = None):
        dir_salida = Path(archivo_salida).parent
        dir_salida.mkdir(parents=True, exist_ok=True)

        with pd.ExcelWriter(archivo_salida, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Reporte", index=False, startrow=1)

        wb = load_workbook(archivo_salida)
        ws = wb["Reporte"]

        if titulo:
            ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(df.columns))
            ws["A1"] = titulo
            ws["A1"].font = self.title_font
            ws["A1"].alignment = Alignment(horizontal="left", vertical="center")

        self._formatear_hoja(ws)

        if titulo:
            ws.row_dimensions[1].height = 30

        wb.save(archivo_salida)
        print(f"Reporte formateado guardado: {archivo_salida}")

def generar_reporte_resumen(df: pd.DataFrame, archivo_salida: str):
    """Genera un reporte resumen con estadísticas descriptivas."""
    with pd.ExcelWriter(archivo_salida, engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="Datos", index=False)

        workbook = writer.book
        header_format = workbook.add_format({
            'bold': True, 'bg_color': '#1F4E79', 'font_color': 'white',
            'border': 1, 'align': 'center', 'valign': 'vcenter'
        })
        worksheet = writer.sheets["Datos"]
        for col_num, col_name in enumerate(df.columns.values):
            worksheet.write(0, col_num, col_name, header_format)

        cols_numericas = df.select_dtypes(include=["number"]).columns
        if not cols_numericas.empty:
            sheet_resumen = workbook.add_worksheet("Resumen")
            resumen = df[cols_numericas].describe().round(2)
            resumen.to_excel(writer, sheet_name="Resumen Estadístico", startrow=1)
            sheet_res = writer.sheets["Resumen Estadístico"]
            sheet_res.write(0, 0, "Estadísticas Descriptivas", workbook.add_format({'bold': True, 'font_size': 12}))

    return archivo_salida

if __name__ == "__main__":
    df = pd.DataFrame({
        "Producto": ["A", "B", "C", "D", "E"],
        "Ventas": [15000, 22000, 18000, 30000, 12500],
        "Crecimiento": [0.15, 0.22, -0.05, 0.30, 0.10],
        "Participacion": [0.20, 0.25, 0.15, 0.30, 0.10],
    })

    formatter = ExcelFormatter()
    ruta = Path(__file__).parent.parent / "output" / "reporte_ejemplo.xlsx"
    formatter.crear_reporte_formateado(df, str(ruta), "Reporte de Ventas - 2025")
