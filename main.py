import sys
from pathlib import Path
import pandas as pd
sys.path.append(str(Path(__file__).parent))

def generar_datos_prueba():
    from scripts.consolidator import generar_datos_ejemplo
    from scripts.reports import generar_datos_prueba as gdp
    generar_datos_ejemplo()
    print("Datos de prueba generados en data/raw/")
    df = gdp(200)
    df["total"] = df["ventas"] * df["precio_unitario"] * (1 - df["descuento"])
    return df

def consolidar():
    from scripts.consolidator import consolidar_archivos
    print("Consolidando archivos...")
    df = consolidar_archivos(str(Path(__file__).parent / "data" / "raw"))
    if not df.empty:
        print(f"Total: {len(df)} filas, {df['archivo_origen'].nunique()} archivos")
    return df

def limpiar(df):
    from scripts.cleaner import pipeline_limpieza
    print("Limpiando datos...")
    return pipeline_limpieza(df)

def reportar(df):
    from scripts.reports import ReportGenerator
    rg = ReportGenerator()
    archivo = rg.crear_reporte_ejecutivo(df, "Reporte Automatizado")
    rg.dividir_por_categoria(df, "region")
    return archivo

def graficar(df):
    from scripts.charts import generar_libro_con_graficos
    ruta = str(Path(__file__).parent / "output" / "dashboard_automatico.xlsx")
    generar_libro_con_graficos(df, ruta)
    return ruta

def formatear(archivo):
    from scripts.formatter import ExcelFormatter
    ExcelFormatter().aplicar_formato(archivo)

def pipeline_completo():
    print("=" * 50)
    print("  EXCEL AUTOMATION - PIPELINE COMPLETO")
    print("=" * 50)

    df = generar_datos_prueba()
    limpiar(df)

    reportar(df)
    ruta_graficos = graficar(df)

    print("=" * 50)
    print("  ARCHIVOS GENERADOS en output/")
    print(f"  - Dashboard con gráficos: {Path(ruta_graficos).name}")
    print("=" * 50)

if __name__ == "__main__":
    pipeline_completo()
