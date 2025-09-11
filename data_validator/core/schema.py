import pandas as pd
import pandera.pandas as pa
from pandera.pandas import Column, DataFrameSchema, Check

class CustomChecks:
    """
    Validaciones personalizadas para usar con Pandera.
    """

    @staticmethod
    def age_range_check(allowed_ranges: list[str]) -> "Check":
        """
        Validación para rangos de edad específicos.

        Parámetros:
        allowed_ranges (list[str]): Lista de rangos de edad permitidos.

        Retorna:
        Check: Validador Pandera para rangos de edad.
        """
        def _check(series: pd.Series) -> pd.Series:
            return series.isin(allowed_ranges)
        return Check(_check, error="Rango de edad no válido")
    
    @staticmethod
    def pais_check() -> "Check":
        """
        Validación para el campo país: solo 'El Salvador' o '222'.

        Retorna:
        Check: Validador Pandera para país.
        """
        def _check(series: pd.Series) -> pd.Series:
            return series.isin(['El Salvador', '222'])
        return Check(_check, error="País debe ser 'El Salvador' o '222'")

    @staticmethod
    def bit_values_check() -> "Check":
        """
        Validación para valores BIT (0 o 1).

        Retorna:
        Check: Validador Pandera para valores 0 o 1.
        """
        def _check(series: pd.Series) -> pd.Series:
            return series.isin([0, 1])
        return Check(_check, error="Valor debe ser 0 o 1")

    @staticmethod
    def gender_check() -> "Check":
        """
        Validación para género.

        Retorna:
        Check: Validador Pandera para género ("Femenino" o "Masculino").
        """
        def _check(series: pd.Series) -> pd.Series:
            return series.isin(['Femenino', 'Masculino'])
        return Check(_check, error="Género debe ser 'Femenino' o 'Masculino'")

    @staticmethod
    def date_format_check(format_pattern: str = r'^\d{2}/\d{2}/\d{4}$') -> "Check":
        """
        Validación para formato de fecha DD/MM/YYYY.

        Parámetros:
        format_pattern (str): Patrón regex para el formato de fecha.

        Retorna:
        Check: Validador Pandera para fechas DD/MM/YYYY.
        """
        def _check(series: pd.Series) -> pd.Series:
            return series.astype(str).str.match(format_pattern)
        return Check(_check, error="Formato de fecha inválido, esperado: DD/MM/YYYY")

    @staticmethod
    def past_date_check() -> "Check":
        """
        Validación para fechas en el pasado.

        Retorna:
        Check: Validador Pandera para fechas anteriores a hoy.
        """
        def _check(series: pd.Series) -> pd.Series:
            try:
                dates = pd.to_datetime(series, format='%d/%m/%Y', errors='coerce')
                return dates < pd.Timestamp.now()
            except Exception:
                return pd.Series([False] * len(series))
        return Check(_check, error="La fecha debe ser anterior a hoy")
    

def create_user_schema() -> DataFrameSchema:
    """
    Crea el esquema de usuarios basado en las especificaciones de tabla.

    Retorna:
    DataFrameSchema: Esquema Pandera para la validación de usuarios.

    Ejemplo:
    >>> schema = create_user_schema()
    """
    try:
        # Rangos de edad según tabla
        age_ranges = ['18-25', '26-32', '33-40', '41-47', '48-55', '56-65', '66-más']
        schema = DataFrameSchema({
            # ID Usuario Anonimizado
            "id_usuario": Column(
                object,
                checks=[
                    Check.str_length(min_value=64, max_value=64)
                ],
                nullable=False,
                description="Un identificador único anonimizado para cada cliente con SHA-256"
            ),
            # Género
            "genero": Column(
                object,
                checks=[
                    CustomChecks.gender_check(),
                    Check.str_length(max_value=10)
                ],
                nullable=False,
                description="Género 'Femenino' o 'Masculino' asociado al DUI"
            ),
            # Fecha de Nacimiento
            "fecha_nacimiento": Column(
                object,  # Mantenemos como string para validar formato
                checks=[
                    CustomChecks.date_format_check(),
                    CustomChecks.past_date_check()
                ],
                nullable=False,
                description="La fecha de nacimiento del cliente en formato DD/MM/YYYY"
            ),
            # Edad (rango)
            "edad": Column(
                object,
                checks=[
                    CustomChecks.age_range_check(age_ranges),
                    Check.str_length(max_value=150)
                ],
                nullable=False,
                description="Rango de edad donde se ubica el cliente"
            ),
            # Departamento
            "departamento": Column(
                object,
                checks=[Check.str_length(max_value=150)],
                nullable=False,
                description="El departamento en el que reside el usuario"
            ),
            # Distrito
            "distrito": Column(
                object,
                checks=[Check.str_length(max_value=150)],
                nullable=True,
                description="El distrito en el que reside el usuario"
            ),
            # Municipio
            "municipio": Column(
                object,
                checks=[Check.str_length(max_value=150)],
                nullable=False,
                description="El municipio en el que reside el usuario"
            ),
            # País
            "pais": Column(
                object,
                checks=[CustomChecks.pais_check(), Check.str_length(max_value=150)],
                nullable=False,
                description="El país en el que reside el usuario (solo 'El Salvador' o '222')"
            ),
            # Tenencias de cuentas (campos BIT)
            "tiene_cuenta_ahorro": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente posee una cuenta de ahorro activa"
            ),
            "tiene_cuenta_corriente": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente posee una cuenta corriente activa"
            ),
            "tiene_cuenta_plazos": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente posee una cuenta a plazos activa"
            ),
            "tiene_tarjeta_credito": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente tiene contratado el producto de tarjeta de crédito"
            ),
            "tiene_tarjeta_debito": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente tiene contratado el producto de tarjeta de débito"
            ),
            "tiene_credito_personal": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente tiene activo un crédito de consumo o préstamo personal"
            ),
            "tiene_credito_vivienda": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente tiene activo un crédito hipotecario o préstamo de vivienda"
            ),
            "tiene_banca_en_linea": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente posee banca en línea"
            ),
            "tiene_app_banco": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente posee la aplicación móvil del banco"
            ),
            "realizo_tx_planilla_ult_mes": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente ejecutó al menos una transacción financiera durante el último mes"
            ),
            "recibio_remesas_ult_mes": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente ejecutó al menos una transacción financiera durante el último mes calendario"
            ),
            # Cantidades de transacciones (enteros no negativos)
            "cant_tx_cuenta_ahorro_ult_mes": Column(
                int,
                checks=[Check.greater_than_or_equal_to(0)],
                nullable=False,
                description="Cantidad de veces que el cliente realizó transacciones en el último mes desde su cuenta de ahorro"
            ),
            "cant_tx_cuenta_corriente_ult_mes": Column(
                int,
                checks=[Check.greater_than_or_equal_to(0)],
                nullable=False,
                description="Cantidad de veces que el cliente realizó transacciones en el último mes desde su cuenta corriente"
            ),
            "cant_tx_tarjeta_credito_ult_mes": Column(
                int,
                checks=[Check.greater_than_or_equal_to(0)],
                nullable=False,
                description="Cantidad de veces que el cliente realizó transacciones en el último mes desde su tarjeta de crédito"
            ),
            "cant_tx_tarjeta_debito_ult_mes": Column(
                int,
                checks=[Check.greater_than_or_equal_to(0)],
                nullable=False,
                description="Cantidad de veces que el cliente realizó transacciones en el último mes desde su tarjeta de débito"
            ),
            "cant_tx_transfer365_ult_mes": Column(
                int,
                checks=[Check.greater_than_or_equal_to(0)],
                nullable=False,
                description="Cantidad de veces que el cliente realizó transacciones en el último mes desde Transfer365/UNI"
            ),
            # Compras con tarjetas
            "cant_compras_tarjeta_credito_ult_mes": Column(
                int,
                checks=[Check.greater_than_or_equal_to(0)],
                nullable=False,
                description="Cantidad de veces que el cliente realizó compras utilizando su tarjeta de crédito"
            ),
            "cant_compras_tarjeta_debito_ult_mes": Column(
                int,
                checks=[Check.greater_than_or_equal_to(0)],
                nullable=False,
                description="Cantidad de veces que el cliente realizó compras utilizando su tarjeta de débito"
            ),
            # Obtención de nuevos productos (campos BIT)
            "obtuvo_credito_personal_ult_mes": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente ejecutó al menos una transacción financiera durante el último mes calendario para crédito personal"
            ),
            "obtuvo_credito_vivienda_ult_mes": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente ejecutó al menos una transacción financiera durante el último mes calendario para crédito de vivienda"
            ),
            "obtuvo_cuenta_plazos_ult_mes": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente ejecutó al menos una transacción financiera durante el último mes calendario para cuenta de depósitos a plazos"
            ),
            # Intensidad de uso servicios digitales
            "uso_banca_en_linea_ult_mes": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente utilizó banca en línea en el último mes"
            ),
            "uso_app_banco_ult_mes": Column(
                int,
                checks=[CustomChecks.bit_values_check()],
                nullable=False,
                description="Indicador binario: si el cliente utilizó app móvil en el último mes"
            )
        })
        return schema
    except Exception as e:
        print(f"Error creando el esquema: {e}")
        raise