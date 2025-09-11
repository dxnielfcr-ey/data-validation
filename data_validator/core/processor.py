from dataclasses import dataclass
import numpy as np
import pandera.pandas as pa
from pandera.pandas import DataFrameSchema
from typing import Dict, List, Any
import pandas as pd
from data_validator.reports import GeneralReportEntry, GeneralReportAggregator

@dataclass
class ValidationReport:
    """
    Reporte detallado de validación de datos.

    Parámetros:
    total_records (int): Número total de registros.
    valid_records (int): Número de registros válidos.
    invalid_records (int): Número de registros inválidos.
    errors_by_column (Dict[str, List[str]]): Errores agrupados por columna.
    summary_stats (Dict[str, Any]): Estadísticas resumidas.
    error_details (List[Dict[str, Any]]): Detalles por error.
    """
    total_records: int
    valid_records: int
    invalid_records: int
    errors_by_column: Dict[str, List[str]]
    summary_stats: Dict[str, Any]
    error_details: List[Dict[str, Any]]

class PanderaDataProcessor:
    """
    Procesador de datos usando Pandera para validación.

    Métodos:
    validate_dataframe(df): Valida un DataFrame y genera un reporte detallado.
    generate_column_validation_report(df, institucion): Genera un reporte por columna.
    generate_sample_data(num_records): Genera datos de muestra válidos.
    """
    def __init__(self, schema: "DataFrameSchema") -> None:
        self.schema = schema

    def validate_dataframe(self, df: pd.DataFrame) -> ValidationReport:
        """
        Valida un DataFrame completo y genera reporte detallado.

        Parámetros:
        df (pd.DataFrame): DataFrame a validar.

        Retorna:
        ValidationReport: Reporte detallado de validación.
        """
        total_records = len(df)
        errors_by_column: Dict[str, List[str]] = {}
        error_details: List[Dict[str, Any]] = []
        valid_records = 0

        try:
            validated_df = self.schema.validate(df, lazy=True)
            valid_records = len(validated_df)
        except Exception as e:
            if isinstance(e, pa.errors.SchemaErrors):
                for error in e.schema_errors:
                    column = error.schema.name if hasattr(error.schema, 'name') else 'Unknown'
                    if column not in errors_by_column:
                        errors_by_column[column] = []
                    error_msg = f"Error en columna '{column}': {error.check}"
                    errors_by_column[column].append(error_msg)
                    error_details.append({
                        'column': column,
                        'check': str(error.check),
                        'error_message': error_msg,
                        'failing_cases': error.failure_cases.to_dict(orient="records")
                    })
            else:
                print(f"Error inesperado en validación Pandera: {e}")

        summary_stats = self._calculate_summary_stats(df, errors_by_column)
        return ValidationReport(
            total_records=total_records,
            valid_records=max(0, valid_records),
            invalid_records=total_records - max(0, valid_records),
            errors_by_column=errors_by_column,
            summary_stats=summary_stats,
            error_details=error_details
        )

    def _calculate_summary_stats(self, df: pd.DataFrame, errors_by_column: Dict[str, List[str]]) -> Dict[str, Any]:
        """
        Calcula estadísticas resumidas del DataFrame.

        Parámetros:
        df (pd.DataFrame): DataFrame original.
        errors_by_column (Dict[str, List[str]]): Errores agrupados por columna.

        Retorna:
        Dict[str, Any]: Estadísticas resumidas.
        """
        try:
            stats = {
                'total_columns': len(df.columns),
                'columns_with_errors': len(errors_by_column),
                'error_rate_by_column': {},
                'missing_values_by_column': {},
                'data_types': {}
            }
            for col in df.columns:
                error_count = len(errors_by_column.get(col, []))
                stats['error_rate_by_column'][col] = error_count
                stats['missing_values_by_column'][col] = df[col].isnull().sum()
                stats['data_types'][col] = str(df[col].dtype)
            return stats
        except Exception as e:
            print(f"Error al calcular estadísticas resumidas: {e}")
            return {}

    def generate_column_validation_report(self, df: pd.DataFrame, institucion: str) -> List[GeneralReportEntry]:
        """
        Genera un reporte por columna para una institución.

        Parámetros:
        df (pd.DataFrame): DataFrame a validar.
        institucion (str): Nombre de la institución.

        Retorna:
        List[GeneralReportEntry]: Lista de entradas por columna.
        """
        schema_columns = self.schema.columns
        entries: List[GeneralReportEntry] = []
        error_msgs_by_column: Dict[str, List[str]] = {}

        try:
            validated_df = self.schema.validate(df, lazy=True)
            error_columns = set()
        except pa.errors.SchemaErrors as e:
            error_columns = set([err.schema.name for err in e.schema_errors if hasattr(err.schema, "name")])
            for error in e.schema_errors:
                column = error.schema.name if hasattr(error.schema, "name") else "Unknown"
                msg = str(error.check)
                if hasattr(error, "error") and error.error:
                    msg = error.error
                error_msgs_by_column.setdefault(column, []).append(msg)
        except Exception as e:
            print(f"Error inesperado en validación por columna: {e}")
            error_columns = set()

        for col_name, col_schema in schema_columns.items():
            col_dtype = str(df[col_name].dtype) if col_name in df.columns else "NO PRESENTE"
            cumple_tipo = (col_dtype in ["string", "object"]) if col_schema.dtype == str else (col_dtype == str(col_schema.dtype))
            cumple_val = col_name not in error_columns and cumple_tipo
            val_no_cumple = error_msgs_by_column.get(col_name, [])
            if not cumple_tipo:
                val_no_cumple.append("Tipo de dato incorrecto")
            entry = GeneralReportEntry(
                institucion=institucion,
                columna=col_name,
                tipo_dato=col_dtype,
                cumple_validacion=cumple_val,
                cumple_tipo_dato=cumple_tipo,
                validaciones_no_cumple=val_no_cumple
            )
            entries.append(entry)
        return entries

    def generate_sample_data(self, num_records: int = 10) -> pd.DataFrame:
        """
        Genera datos de muestra válidos según el esquema.

        Parámetros:
        num_records (int): Número de registros a generar.

        Retorna:
        pd.DataFrame: DataFrame con datos de muestra válidos.
        """
        try:
            sample_data: List[Dict[str, Any]] = []
            age_ranges = ['18-25', '26-32', '33-40', '41-47', '48-55', '56-65', '66-más']
            genders = ['Femenino', 'Masculino']
            departments = ['San Salvador', 'La Libertad', 'Santa Ana', 'Sonsonate', 'Usulután']

            for i in range(num_records):
                record = {
                    'id_usuario': f'{i:064d}',
                    'genero': np.random.choice(genders),
                    'fecha_nacimiento': f'{np.random.randint(1, 29):02d}/{np.random.randint(1, 13):02d}/{np.random.randint(1950, 2005)}',
                    'edad': np.random.choice(age_ranges),
                    'departamento': np.random.choice(departments),
                    'distrito': f'Distrito_{i}',
                    'municipio': f'Municipio_{i}',
                    'pais': 'El Salvador',
                    'tiene_cuenta_ahorro': np.random.choice([0, 1]),
                    'tiene_cuenta_corriente': np.random.choice([0, 1]),
                    'tiene_cuenta_plazos': np.random.choice([0, 1]),
                    'tiene_tarjeta_credito': np.random.choice([0, 1]),
                    'tiene_tarjeta_debito': np.random.choice([0, 1]),
                    'tiene_credito_personal': np.random.choice([0, 1]),
                    'tiene_credito_vivienda': np.random.choice([0, 1]),
                    'tiene_banca_en_linea': np.random.choice([0, 1]),
                    'tiene_app_banco': np.random.choice([0, 1]),
                    'realizo_tx_planilla': np.random.choice([0, 1]),
                    'recibio_remesas': np.random.choice([0, 1]),
                    'cant_tx_cuenta_ahorro': np.random.randint(0, 50),
                    'cant_tx_cuenta_corriente': np.random.randint(0, 30),
                    'cant_tx_tarjeta_credito': np.random.randint(0, 20),
                    'cant_tx_tarjeta_debito': np.random.randint(0, 40),
                    'cant_tx_transfer365': np.random.randint(0, 15),
                    'cant_compras_tarjeta_credito': np.random.randint(0, 25),
                    'cant_compras_tarjeta_debito': np.random.randint(0, 35),
                    'obtuvo_credito_personal': np.random.choice([0, 1]),
                    'obtuvo_credito_vivienda': np.random.choice([0, 1]),
                    'obtuvo_cuenta_plazos': np.random.choice([0, 1]),
                    'uso_banca_en_linea': np.random.choice([0, 1]),
                    'uso_app_banco': np.random.choice([0, 1])
                }
                sample_data.append(record)
            return pd.DataFrame(sample_data)
        except Exception as e:
            print(f"Error generando datos de muestra: {e}")
            return pd.DataFrame()