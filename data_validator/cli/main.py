import os
import warnings
from dotenv import load_dotenv
import pandas as pd
import pandera.pandas as pa
from functools import reduce
from typing import Any
from data_validator.core import create_user_schema
from data_validator.core.processor import PanderaDataProcessor
from data_validator.reports.general_report import GeneralReportEntry, GeneralReportAggregator
from data_validator.utils.file_ops import combinar_archivos, map_dtype, obtener_dataframes_csv

warnings.filterwarnings("ignore", category=FutureWarning)

def procesar_todas_instituciones() -> None:
    """
    Procesa todas las carpetas de instituciones en el path base.
    Genera por cada banco un archivo Excel con tres hojas:
    - 'Columnas': reporte de validación por columna
    - 'Registros Erroneos': registros que no pasaron la validación
    - 'Resumen': resumen con cantidad de registros válidos, inválidos y nulos por columna
    También genera un reporte general.

    Ejemplo:
    >>> procesar_todas_instituciones()
    """
    try:
        load_dotenv()

        base_path: str = f'{os.getenv("TEST_PATH")}'
        instituciones: list[str] = [d for d in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, d))]
        general_aggregator = GeneralReportAggregator()

        # Directorio de salida para los reportes
        output_dir = r"C:/ReportesDatos"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        for banco in instituciones:
            path_banco: str = os.path.join(base_path, banco)
            print(f"\nProcesando institución: {banco}")
            try:
                dfs = obtener_dataframes_csv(path_banco)
                if not dfs:
                    print(f"No hay datos para procesar en {banco}.")
                    continue
                else:
                    df_banco: pd.DataFrame = combinar_archivos(path_banco)
                if df_banco.empty:
                    print(f"No hay datos para procesar en {banco}.")
                    continue

                if "id_usuario" in df_banco.columns:
                    df_banco["id_usuario"] = df_banco["id_usuario"].astype(str)

                schema = create_user_schema()
                data_processor = PanderaDataProcessor(schema)

                entries: list[GeneralReportEntry] = data_processor.generate_column_validation_report(df_banco, banco)
                df_banco_report: pd.DataFrame = pd.DataFrame([e.__dict__ for e in entries])
                df_banco_report["tipo_dato"] = df_banco_report["tipo_dato"].apply(map_dtype)

                # Validación y registros inválidos
                try:
                    schema.validate(df_banco, lazy=True)
                    invalid_idx: list[Any] = []
                except pa.errors.SchemaErrors as e:
                    if "index" in e.failure_cases.columns:
                        invalid_idx = e.failure_cases["index"].unique().tolist()
                        invalid_idx = [idx for idx in invalid_idx if idx is not None]
                    else:
                        invalid_idx = []
                except Exception as e:
                    print(f"Error de validación Pandera en {banco}: {e}")
                    invalid_idx = []

                if invalid_idx:
                    try:
                        registros_invalidos = df_banco.loc[invalid_idx]
                    except Exception as e:
                        print(f"Error al extraer registros inválidos en {banco}: {e}")
                        registros_invalidos = pd.DataFrame(columns=df_banco.columns)
                else:
                    registros_invalidos = pd.DataFrame(columns=df_banco.columns)

                # Resumen por institución
                try:
                    total_registros = len(df_banco)
                    registros_validos = total_registros - len(registros_invalidos)
                    registros_invalidos_cant = len(registros_invalidos)
                    nulos_por_columna = df_banco.isnull().sum()
                    resumen_df = pd.DataFrame({
                        "Columna": df_banco.columns,
                        "Nulos": nulos_por_columna.values
                    })
                    resumen_general = pd.DataFrame({
                        "Total registros": [total_registros],
                        "Registros válidos": [registros_validos],
                        "Registros inválidos": [registros_invalidos_cant]
                    })
                    # Unimos ambas tablas en una hoja (opcional)
                except Exception as e:
                    print(f"Error creando el resumen para {banco}: {e}")
                    resumen_df = pd.DataFrame()
                    resumen_general = pd.DataFrame()


                # Guarda todo en un solo archivo con tres hojas en la carpeta de reportes
                try:
                    output_file = os.path.join(output_dir, f"reporte_validacion_{banco}.xlsx")
                    with pd.ExcelWriter(output_file) as writer:
                        df_banco_report.to_excel(writer, sheet_name="Columnas", index=False)
                        registros_invalidos.to_excel(writer, sheet_name="Registros Erroneos", index=False)
                        resumen_df.to_excel(writer, sheet_name="Resumen Nulos por columna", index=False)
                        resumen_general.to_excel(writer, sheet_name="Resumen General", index=False)
                    print(f"Archivo '{output_file}' generado correctamente.")
                except Exception as e:
                    print(f"Error al guardar el archivo Excel de {banco}: {e}")

                for entry in entries:
                    general_aggregator.add_entry(entry)

            except Exception as e:
                print(f"Error procesando banco {banco}: {e}")


        # Guardar el reporte general en la carpeta de reportes
        try:
            df_general = general_aggregator.to_dataframe()
            df_general["tipo_dato"] = df_general["tipo_dato"].apply(map_dtype)
            output_general = os.path.join(output_dir, "reporte_general_validacion.xlsx")
            df_general.to_excel(output_general, index=False)
            print(f"Archivo '{output_general}' generado correctamente.")
        except Exception as e:
            print(f"Error al guardar el reporte general: {e}")

    except Exception as e:
        print(f"Error general en procesar_todas_instituciones: {e}")

if __name__ == "__main__":
    procesar_todas_instituciones()