# Data Validator

Herramienta de validación y reporte de datos usando Pandera y Pandas.

## Descripción
Este proyecto permite validar, combinar y generar reportes de calidad de datos provenientes de diferentes instituciones. Utiliza esquemas definidos con Pandera para asegurar la integridad y formato de los datos, y genera reportes detallados en Excel sobre la validez de los registros y columnas.

## Características principales
- Validación automática de datos según un esquema configurable.
- Soporte para múltiples instituciones (procesa carpetas de instituciones).
- Reportes en Excel con:
  - Validación por columna
  - Registros erróneos
  - Resúmenes de nulos y validez
- Reporte general consolidado de todas las instituciones.
- Modularidad para agregar nuevas reglas o reportes fácilmente.

## Estructura del proyecto
```
data_validator/
	 cli/            # Punto de entrada y CLI
	 core/           # Lógica de validación y esquemas
	 reports/        # Generación de reportes
	 utils/          # Utilidades (operaciones de archivos, etc)
docs/               # Documentación adicional
examples/           # Ejemplos de uso
tests/              # Pruebas unitarias
```

## Instalación
1. Clona este repositorio.
2. Instala las dependencias:
	```
	pip install -r requirements.txt
	```
	O bien, si usas el wheel:
	```
	pip install dist/data_validator-0.1.0-py3-none-any.whl
	```

## Uso
1. Configura la variable de entorno `TEST_PATH` en un archivo `.env` con la ruta a la carpeta base de tus instituciones:
	```
	TEST_PATH=C:/ruta/a/tu/carpeta/instituciones
	```
2. Ejecuta el validador:
	```
	python -m data_validator.cli.main
	```
3. Se generarán archivos Excel de reporte por cada institución y un reporte general.

## Personalización
- Puedes modificar el esquema de validación en `data_validator/core/schema.py`.
- Agrega nuevas reglas o reportes creando nuevos módulos en `core/` o `reports/`.

## Requisitos
- Python 3.8+
- pandas
- pandera
- python-dotenv

## Licencia
MIT

## Autor
EY Risk <3