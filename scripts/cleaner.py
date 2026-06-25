import pandas as pd
import numpy as np
import re
from pathlib import Path

def estandarizar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """Limpia y estandariza nombres de columnas."""
    df = df.copy()
    df.columns = (
        df.columns
        .str.lower()
        .str.strip()
        .str.replace(r'\s+', '_', regex=True)
        .str.normalize('NFKD').str.encode('ascii', errors='ignore').str.decode('utf-8')
        .str.replace(r'[^\w]', '_', regex=True)
        .str.replace(r'_+', '_', regex=True)
        .str.strip('_')
    )
    return df

def limpiar_nulos(df: pd.DataFrame, estrategia="media") -> pd.DataFrame:
    """Limpia valores nulos con diferentes estrategias."""
    df = df.copy()
    cols_numericas = df.select_dtypes(include=[np.number]).columns
    cols_texto = df.select_dtypes(include=["object"]).columns

    for col in cols_numericas:
        nulos = df[col].isna().sum()
        if nulos > 0:
            if estrategia == "media":
                df[col] = df[col].fillna(df[col].mean())
            elif estrategia == "mediana":
                df[col] = df[col].fillna(df[col].median())
            elif estrategia == "cero":
                df[col] = df[col].fillna(0)
            print(f"  {col}: {nulos} nulos rellenados con {estrategia}")

    for col in cols_texto:
        nulos = df[col].isna().sum()
        if nulos > 0:
            df[col] = df[col].fillna("Sin dato")
            print(f"  {col}: {nulos} nulos rellenados con 'Sin dato'")

    return df

def detectar_outliers_iqr(df: pd.DataFrame, col: str, factor=1.5) -> pd.DataFrame:
    """Marca outliers usando el método IQR."""
    if col not in df.columns:
        return df
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lim_inf = q1 - factor * iqr
    lim_sup = q3 + factor * iqr
    df[f"{col}_outlier"] = (df[col] < lim_inf) | (df[col] > lim_sup)
    n_outliers = df[f"{col}_outlier"].sum()
    print(f"  {col}: {n_outliers} outliers detectados (IQR x{factor})")
    return df

def limpiar_fechas(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Intenta convertir una columna a fecha."""
    df = df.copy()
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
        nulos = df[col].isna().sum()
        if nulos > 0:
            print(f"  {col}: {nulos} fechas inválidas convertidas a NaT")
    return df

def pipeline_limpieza(df: pd.DataFrame) -> pd.DataFrame:
    print("Iniciando pipeline de limpieza...")
    df = estandarizar_columnas(df)
    df = limpiar_nulos(df)
    df = limpiar_fechas(df, "fecha") if "fecha" in df.columns else df
    cols_numericas = df.select_dtypes(include=[np.number]).columns[:3]
    for col in cols_numericas:
        df = detectar_outliers_iqr(df, col)
    print("Limpieza completada")
    return df

if __name__ == "__main__":
    df = pd.DataFrame({
        "Nombre": ["  Juan  ", "María", None, "Pedro"],
        "Edad": [25, None, 30, 200],
        "Salario": [50000, 60000, None, 55000],
        "Fecha": ["01/01/2024", "invalid", "03/01/2024", "04/01/2024"],
    })
    df = pipeline_limpieza(df)
    print(df)
