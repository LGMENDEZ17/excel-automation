import pandas as pd
from pathlib import Path

def consolidar_archivos(directorio: str, patron="*.xlsx", hoja=0) -> pd.DataFrame:
    """Consolida múltiples archivos Excel en un solo DataFrame."""
    ruta = Path(directorio)
    archivos = list(ruta.glob(patron))
    if not archivos:
        print(f"No se encontraron archivos {patron} en {directorio}")
        return pd.DataFrame()

    todos = []
    for archivo in archivos:
        try:
            df = pd.read_excel(archivo, sheet_name=hoja)
            df["archivo_origen"] = archivo.name
            todos.append(df)
            print(f"  Leído: {archivo.name} ({len(df)} filas)")
        except Exception as e:
            print(f"  Error en {archivo.name}: {e}")

    return pd.concat(todos, ignore_index=True) if todos else pd.DataFrame()

def consolidar_csvs(directorio: str, patron="*.csv") -> pd.DataFrame:
    """Consolida múltiples archivos CSV."""
    ruta = Path(directorio)
    archivos = list(ruta.glob(patron))
    if not archivos:
        return pd.DataFrame()
    todos = [pd.read_csv(f, encoding="utf-8-sig") for f in archivos]
    return pd.concat(todos, ignore_index=True)

def generar_datos_ejemplo():
    """Genera archivos Excel de ejemplo para probar la consolidación."""
    import numpy as np
    dir_data = Path(__file__).parent.parent / "data" / "raw"
    dir_data.mkdir(parents=True, exist_ok=True)

    meses = ["Enero", "Febrero", "Marzo"]
    regiones = ["Norte", "Sur", "Este", "Oeste"]
    productos = ["Producto A", "Producto B", "Producto C"]

    for mes in meses:
        data = {
            "region": np.random.choice(regiones, 20),
            "producto": np.random.choice(productos, 20),
            "ventas": np.random.randint(100, 1000, 20),
            "precio": np.round(np.random.uniform(50, 500, 20), 2),
        }
        df = pd.DataFrame(data)
        df["total"] = df["ventas"] * df["precio"]
        archivo = dir_data / f"ventas_{mes.lower()}.xlsx"
        df.to_excel(archivo, index=False, sheet_name="Ventas")
        print(f"Generado: {archivo}")

if __name__ == "__main__":
    generar_datos_ejemplo()
    print("\nConsolidando archivos...")
    df = consolidar_archivos(str(Path(__file__).parent.parent / "data" / "raw"))
    if not df.empty:
        print(f"\nTotal consolidado: {len(df)} filas")
        print(df.head())
