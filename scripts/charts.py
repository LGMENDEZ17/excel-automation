from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.utils import get_column_letter
from pathlib import Path
import pandas as pd

class ChartGenerator:
    def __init__(self):
        self.colors = ["1F4E79", "2E75B6", "9DC3E6", "BDD7EE", "D6E4F0"]

    def crear_grafico_barras(self, ws, df, categoria_col, valor_col, titulo, fila_inicio=1):
        for i, (_, row) in enumerate(df.iterrows()):
            ws.cell(row=fila_inicio + 1 + i, column=1, value=row[categoria_col])
            ws.cell(row=fila_inicio + 1 + i, column=2, value=row[valor_col])

        chart = BarChart()
        chart.type = "col"
        chart.title = titulo
        chart.y_axis.title = valor_col
        chart.x_axis.title = categoria_col
        chart.style = 10
        chart.width = 18
        chart.height = 12

        data = Reference(ws, min_col=2, min_row=fila_inicio, max_row=fila_inicio + len(df))
        cats = Reference(ws, min_col=1, min_row=fila_inicio + 1, max_row=fila_inicio + len(df))
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.series[0].graphicalProperties.solidFill = self.colors[0]

        ws.add_chart(chart, f"D{fila_inicio}")

    def crear_grafico_pastel(self, ws, df, etiquetas_col, valores_col, titulo, fila_inicio=1):
        for i, (_, row) in enumerate(df.iterrows()):
            ws.cell(row=fila_inicio + 1 + i, column=1, value=row[etiquetas_col])
            ws.cell(row=fila_inicio + 1 + i, column=2, value=row[valores_col])

        chart = PieChart()
        chart.title = titulo
        chart.style = 10
        chart.width = 16
        chart.height = 12

        data = Reference(ws, min_col=2, min_row=fila_inicio, max_row=fila_inicio + len(df))
        cats = Reference(ws, min_col=1, min_row=fila_inicio + 1, max_row=fila_inicio + len(df))
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)

        chart.dataLabels = DataLabelList()
        chart.dataLabels.showPercent = True
        chart.dataLabels.showCatName = True

        for i, color in enumerate(self.colors):
            if i < len(df):
                pt = DataPoint(idx=i)
                pt.graphicalProperties.solidFill = color
                chart.series[0].data_points.append(pt)

        ws.add_chart(chart, f"D{fila_inicio}")

    def crear_grafico_linea(self, ws, df, x_col, y_cols, titulo, fila_inicio=1):
        for i, col in enumerate([x_col] + y_cols):
            for j, val in enumerate(df[col]):
                ws.cell(row=fila_inicio + 1 + j, column=i + 1, value=val)

        chart = LineChart()
        chart.title = titulo
        chart.style = 10
        chart.width = 18
        chart.height = 12
        chart.y_axis.title = "Valor"

        for i in range(len(y_cols)):
            data = Reference(ws, min_col=i + 2, min_row=fila_inicio, max_row=fila_inicio + len(df))
            chart.add_data(data, titles_from_data=True)

        cats = Reference(ws, min_col=1, min_row=fila_inicio + 1, max_row=fila_inicio + len(df))
        chart.set_categories(cats)

        ws.add_chart(chart, f"E{fila_inicio}")

def generar_libro_con_graficos(df_datos, archivo_salida: str):
    """Ejemplo completo: crea un libro con múltiples gráficos."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Datos"

    for i, col in enumerate(df_datos.columns, 1):
        ws.cell(row=1, column=i, value=col)
    for i, (_, row) in enumerate(df_datos.iterrows()):
        for j, col in enumerate(df_datos.columns, 1):
            ws.cell(row=i + 2, column=j, value=row[col])

    charts = ChartGenerator()

    ws_barras = wb.create_sheet("Barras")
    df_agrupado = df_datos.groupby("producto")["ventas"].sum().reset_index().head(10)
    charts.crear_grafico_barras(ws_barras, df_agrupado, "producto", "ventas", "Top 10 Ventas por Producto")

    ws_pastel = wb.create_sheet("Pastel")
    df_cat = df_datos.groupby("categoria")["ventas"].sum().reset_index()
    charts.crear_grafico_pastel(ws_pastel, df_cat, "categoria", "ventas", "Distribución por Categoría")

    ws_linea = wb.create_sheet("Tendencia")
    df_trend = df_datos.groupby("fecha")["ventas"].sum().reset_index().sort_values("fecha")
    charts.crear_grafico_linea(ws_linea, df_trend, "fecha", ["ventas"], "Tendencia de Ventas")

    wb.save(archivo_salida)
    print(f"Libro con gráficos guardado: {archivo_salida}")

if __name__ == "__main__":
    import numpy as np
    np.random.seed(42)

    df = pd.DataFrame({
        "producto": np.random.choice(["Laptop", "Mouse", "Teclado", "Monitor", "Tablet"], 100),
        "categoria": np.random.choice(["Electrónica", "Accesorios", "Periféricos"], 100),
        "ventas": np.random.randint(10, 500, 100),
        "fecha": pd.date_range("2025-01-01", periods=100, freq="D"),
    })

    ruta = str(Path(__file__).parent.parent / "output" / "dashboard_graficos.xlsx")
    generar_libro_con_graficos(df, ruta)
