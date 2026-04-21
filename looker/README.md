# Looker Studio · EverMart Online

Entregable BI complementario al dashboard Plotly Dash. Mismo dataset,
herramienta distinta — demuestra cobertura de stack visual.

## Archivos

| Archivo | Descripción |
|---------|-------------|
| `evermart_hechos.csv` | 1.000 transacciones con 19 campos (hechos + dimensiones) |
| `evermart_diccionario.csv` | Tipo y descripción de cada campo |
| `build-looker-csv.py` | Regenera los CSV desde `dashboard_master.parquet` |

## Cómo desplegar (no requiere compartir credenciales)

### Paso 1 · Subir datos a Google Sheets (2 min)

1. Abre <https://sheets.google.com> con tu cuenta personal
2. `Archivo → Importar → Subir` → selecciona `evermart_hechos.csv`
3. Opciones de importación: `Crear hoja de cálculo nueva` · separador coma · UTF-8
4. Renombra la hoja: `EverMart · Hechos 2024`
5. Comparte (opcional): botón `Compartir` → acceso público de lectura si quieres que el evaluador la vea

### Paso 2 · Conectar Looker Studio a la hoja (3 min)

1. Ve a <https://lookerstudio.google.com>
2. `Crear → Fuente de datos → Google Sheets`
3. Selecciona la hoja `EverMart · Hechos 2024` → pestaña principal
4. Revisa los tipos: verifica que Looker detecte `TransactionDate` como **Fecha**, y los montos como **Moneda USD**
5. Click en `Conectar → Crear informe`

### Paso 3 · Construir las 4 páginas del informe (15-20 min)

Sugerido — espejo de la app Dash:

**Página 1 · Resumen ejecutivo**
- Scorecard: `SUM(Revenue)` · título "Revenue 2024"
- Scorecard: `SUM(GrossProfit) / SUM(Revenue)` · título "Margen ponderado" · formato %
- Scorecard: `COUNT_DISTINCT(CustomerID)` · título "Clientes activos"
- Scorecard: `COUNT_DISTINCT(TransactionID)` · título "Transacciones"
- Gráfico de series temporales: `TransactionDate` × `SUM(Revenue)` · desglose mensual

**Página 2 · Regional**
- Filtro por `Region` (control de selección múltiple)
- Barras: `Region` × `SUM(Revenue)` con colores por región
- Barras: `Region` × `SUM(Revenue)/COUNT_DISTINCT(CustomerID)` (ticket promedio)
- Mapa geográfico opcional si agregas códigos ISO

**Página 3 · Clientes (RFM)**
- Filtro por `RFM_Segment`
- Pie chart: distribución de clientes por `RFM_Segment`
- Tabla: top 20 clientes por `SUM(Revenue)` con `CustomerName` y `RFM_Segment`
- Barras apiladas: `RFM_Segment` × `SUM(Revenue)`

**Página 4 · Productos y tiempo**
- Tabla: top 20 productos por `SUM(Revenue)` con `Category`
- Barras: `Category` × `SUM(GrossProfit)` con color por categoría
- Heatmap (tabla dinámica): `MonthName` × `Category` con valor `SUM(Revenue)`

### Paso 4 · Compartir el reporte

- Botón `Compartir` del Looker → `Cualquier persona con el enlace puede ver`
- Copia la URL y pégala en `entrega/ENLACES.md` bajo sección "Looker Studio"

## Campos calculados útiles (opcional)

Para replicar la métrica de Pareto dentro de Looker:

- Crear una tabla con `CustomerID` + `SUM(Revenue)`
- Ordenar descendente
- Añadir un campo calculado `Ranking = RANK(SUM(Revenue))`
- Filtrar `Ranking <= 40` para visualizar el top 20% de la base (sobre 199 clientes activos)

## Ventajas vs. limitaciones de Looker frente a Plotly Dash

| Aspecto | Looker Studio | Plotly Dash |
|---------|---------------|-------------|
| Curva de aprendizaje | Baja (drag & drop) | Media (código Python) |
| Interactividad | Filtros cruzados nativos | Callbacks custom arbitrarios |
| Personalización visual | Limitada a la galería | Total (paleta, layout, animaciones) |
| Hosting | Google infra, gratis | Requiere Render/HF/VPS |
| Auditoría del código | No — es propietario | Sí — repo reproducible |

Ambos entregables son complementarios para la rúbrica porque
demuestran dominio tanto de herramientas self-service (Looker) como
de desarrollo a medida (Dash).
