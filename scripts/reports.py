import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime

class ReportGenerator:
    def __init__(self):
        self.dir_output = Path(__file__).parent.parent / "output"
        self.dir_output.mkdir(parents=True, exist_ok=True)

    def reporte_ventas_diarias(self, df: pd.DataFrame, fecha_reporte: str = None):
        fecha = fecha_reporte or datetime.now().strftime("%Y-%m-%d")
        resumen = df.describe()
        return {"fecha": fecha, "registros": len(df), "resumen": resumen.to_dict()}

    def crear_reporte_ejecutivo(self, df: pd.DataFrame, titulo: str = "Reporte Ejecutivo"):
        from .formatter import ExcelFormatter
        formatter = ExcelFormatter()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo = self.dir_output / f"reporte_ejecutivo_{timestamp}.xlsx"

        with pd.ExcelWriter(archivo, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Datos", index=False, startrow=1)

            cols_numericas = df.select_dtypes(include=[np.number]).columns
            if not cols_numericas.empty:
                resumen = df[cols_numericas].describe().round(2)
                resumen.to_excel(writer, sheet_name="Resumen Estadístico")

            if "producto" in df.columns and "ventas" in df.columns:
                top = df.groupby("producto")["ventas"].sum().nlargest(10).reset_index()
                top.to_excel(writer, sheet_name="Top 10 Productos", index=False)

        formatter.aplicar_formato(str(archivo))
        return str(archivo)

    def dividir_por_categoria(self, df: pd.DataFrame, col_categoria: str):
        categorias = df[col_categoria].unique()
        archivos_generados = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        for cat in categorias:
            df_filtrado = df[df[col_categoria] == cat]
            archivo = self.dir_output / f"{col_categoria}_{cat}_{timestamp}.xlsx"

            with pd.ExcelWriter(archivo, engine="openpyxl") as writer:
                df_filtrado.to_excel(writer, sheet_name=f"Datos {cat}", index=False)

            archivos_generados.append(str(archivo))
            print(f"Generado: {archivo.name} ({len(df_filtrado)} filas)")

        return archivos_generados

def generar_datos_prueba(n=200):
    np.random.seed(42)
    return pd.DataFrame({
        "fecha": pd.date_range("2025-01-01", periods=n, freq="D"),
        "producto": np.random.choice(["Laptop Gamer", "Smartphone X", "Tablet Pro", "Auriculares BT", "Smartwatch"], n),
        "categoria": np.random.choice(["Electrónica", "Tecnología", "Accesorios"], n),
        "region": np.random.choice(["Norte", "Sur", "Este", "Oeste"], n),
        "vendedor": np.random.choice(["Ana", "Carlos", "María", "José", "Laura"], n),
        "ventas": np.random.randint(5, 200, n),
        "precio_unitario": np.round(np.random.uniform(100, 5000, n), 2),
        "descuento": np.round(np.random.uniform(0, 0.3, n), 2),
    })

if __name__ == "__main__":
    df = generar_datos_prueba(100)
    df["total"] = df["ventas"] * df["precio_unitario"] * (1 - df["descuento"])

    rg = ReportGenerator()
    archivo = rg.crear_reporte_ejecutivo(df, "Reporte de Ventas - Q1 2025")
    print(f"Reporte creado: {archivo}")

    rg.dividir_por_categoria(df, "region")
