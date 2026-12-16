# 2028_AGENTE_ASPEL

Plataforma independiente para importar, normalizar, analizar y consolidar información administrativa y contable procedente de Aspel COI y SAE.

## Objetivo inicial

Construir un modelo de datos propio. Los archivos exportados por Aspel son fuentes de entrada; sus diseños, encabezados y formatos no definen la estructura interna de esta plataforma.

## Principios

- No modifica Aspel ni sus registros.
- No requiere instalar componentes en el servidor RDP para la primera etapa.
- Importación inicial desde CSV.
- Conserva el archivo original y sus metadatos de importación para trazabilidad.
- Mantiene separadas las empresas, periodos, cuentas, pólizas, transacciones y reglas de consolidación.
- Las homologaciones y eliminaciones requieren revisión; la IA no contabiliza ajustes por su cuenta.

## Arquitectura inicial

- Python y Streamlit: interfaz.
- SQLite en desarrollo local; la arquitectura permitirá migrar a PostgreSQL para despliegue multiusuario.
- Pandas: lectura y transformación de archivos.
- Capa de importación: detección de delimitador, codificación y encabezados.
- Modelo interno: empresas, periodos, catálogos, balanzas, pólizas, contrapartes intercompañía, conciliaciones y ajustes.

## Ejecutar localmente

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Primera etapa

1. Registrar empresas del grupo.
2. Importar archivos CSV sin exigir una plantilla fija.
3. Revisar y confirmar la interpretación de columnas.
4. Guardar datos en el modelo propio.
5. Construir homologación de cuentas.
6. Conciliar operaciones intercompañía.
7. Preparar estados consolidados después de validar reglas y eliminaciones.

## Seguridad

No guardar contraseñas de Aspel, archivos sensibles ni credenciales en GitHub. Los datos contables reales deben mantenerse en un entorno privado y con acceso restringido.