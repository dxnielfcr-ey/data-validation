import os
import pandas as pd
import chardet

TYPE_MAP: dict[str, str] = {
    "int64": "Int",
    "float64": "Float",
    "object": "String",
    "string": "String",
    "bool": "Bool",
    "datetime64[ns]": "Datetime",
}

def map_dtype(dtype_str: str) -> str:
    """
    Mapea el tipo de dato pandas a un nombre amigable para el reporte.

    Parámetros:
    dtype_str (str): Tipo de dato pandas.

    Retorna:
    str: Tipo de dato amigable para reporte.

    Ejemplo:
    >>> map_dtype("int64")
    'Int'
    """
    return TYPE_MAP.get(dtype_str, dtype_str)

def detectar_codificacion(file_path, num_bytes=10000):
    """
    Detecta la codificación de un archivo usando chardet.
    
    Parámetros:
    file_path (str): Ruta del archivo a analizar.
    num_bytes (int): Número de bytes a leer para la detección.
    
    Retorna:
    str: Codificación detectada.
    
    Ejemplo:
    >>> encoding = detectar_codificacion("archivo.csv")
    """
    with open(file_path, 'rb') as f:
        rawdata = f.read(num_bytes)
    result = chardet.detect(rawdata)
    return result['encoding']

def combinar_archivos(path: str) -> pd.DataFrame:
    """
    Busca archivos .csv y .parquet en el path dado y los combina en un DataFrame.
    Siempre fuerza id_usuario como string.

    Parámetros:
    path (str): Ruta de la carpeta a buscar archivos.

    Retorna:
    pd.DataFrame: DataFrame combinado con los datos encontrados.

    Ejemplo:
    >>> df = combinar_archivos("/ruta/a/carpeta")
    """
    try:
        archivos: list[str] = [f for f in os.listdir(path) if f.endswith('.csv') or f.endswith('.parquet')]
        if not archivos:
            print("No se encontraron archivos CSV o Parquet en la carpeta seleccionada.")
            return pd.DataFrame()
        dataframes: list[pd.DataFrame] = []
        for archivo in archivos:
            archivo_path = os.path.join(path, archivo)
            try:
                if archivo.endswith('.csv'):
                    encoding = detectar_codificacion(archivo_path)
                    df = pd.read_csv(archivo_path, dtype={"id_usuario": str}, encoding=encoding)
                elif archivo.endswith('.parquet'):
                    df = pd.read_parquet(archivo_path)
                    if "id_usuario" in df.columns:
                        df["id_usuario"] = df["id_usuario"].astype(str)
                else:
                    print(f"Formato no soportado para archivo: {archivo}")
                    continue
                dataframes.append(df)
            except Exception as e:
                print(f"Error al leer archivo {archivo}: {e}")
        if dataframes:
            dataframe_final = pd.concat(dataframes, ignore_index=True)
            print("Todos los archivos han sido combinados en un solo DataFrame.")
            return dataframe_final
        else:
            print("No se pudieron combinar archivos, ninguno válido.")
            return pd.DataFrame()
    except Exception as e:
        print(f"Error general en combinar_archivos: {e}")
        return pd.DataFrame()
    
def obtener_dataframes_csv(path):
    archivos = [f for f in os.listdir(path) if f.endswith('.csv')]
    dfs = []
    for archivo in archivos:
        archivo_path = os.path.join(path, archivo)
        encoding = detectar_codificacion(archivo_path)
        df = pd.read_csv(archivo_path, dtype={"id_usuario": str}, encoding=encoding)
        dfs.append(df)
    return dfs