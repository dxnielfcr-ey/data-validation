from dataclasses import dataclass
import pandas as pd

@dataclass
class GeneralReportEntry:
    """
    Representa una entrada de reporte general de validación de columnas.

    Parámetros:
    institucion (str): Nombre de la institución.
    columna (str): Nombre de la columna validada.
    tipo_dato (str): Tipo de dato detectado.
    cumple_validacion (bool): Si la columna pasó todas las validaciones.
    cumple_tipo_dato (bool): Si la columna tiene el tipo de dato correcto.
    validaciones_no_cumple (List[str]): Lista de validaciones no cumplidas.
    """

    institucion: str
    columna: str
    tipo_dato: str
    cumple_validacion: bool
    cumple_tipo_dato: bool
    validaciones_no_cumple: list[str]

class GeneralReportAggregator:
    """
    Agregador de reportes generales para múltiples instituciones.

    Métodos:
    add_entry(entry): Agrega una entrada al reporte.
    to_dataframe(): Convierte todas las entradas en un DataFrame.
    save_to_csv(filename): Guarda el reporte en un archivo CSV.
    """
    def __init__(self) -> None:
        self.entries: list[GeneralReportEntry] = []

    def add_entry(self, entry: GeneralReportEntry) -> None:
        """
        Agrega una entrada al reporte.

        Parámetros:
        entry (GeneralReportEntry): Entrada de reporte a agregar.
        """
        self.entries.append(entry)

    def to_dataframe(self) -> pd.DataFrame:
        """
        Convierte todas las entradas en un DataFrame.

        Retorna:
        pd.DataFrame: DataFrame con todas las entradas del reporte.
        """
        return pd.DataFrame([e.__dict__ for e in self.entries])

    def save_to_csv(self, filename: str) -> None:
        """
        Guarda el reporte en un archivo CSV.

        Parámetros:
        filename (str): Ruta y nombre del archivo CSV a guardar.
        """
        try:
            df = self.to_dataframe()
            df.to_csv(filename, index=False)
        except Exception as e:
            print(f"Error al guardar el reporte en CSV: {e}")