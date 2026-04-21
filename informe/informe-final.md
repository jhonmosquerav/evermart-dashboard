---
title: "Global Insights Analytics · Unidad Retail EverMart Online · Informe Ejecutivo 2024"
subtitle: "Trabajo Final · Visualización Avanzada de Datos C2"
author:
  - Jhon Alexander Mosquera Vanegas
  - Jhon Alexis Santa Barrero
  - Jorge Andres Gualdron Garcia
  - Maria Alejandra Salazar Henao
institution: Universidad de Cataluña
date: 2026-04-20
abstract: |
  EverMart Online, unidad retail del portafolio Global Insights Analytics,
  cerró 2024 con USD 689 996 de ingresos y 38.0% de margen bruto ponderado.
  Este informe integra cinco fuentes heterogéneas (tres CSV estructurados
  de Kaggle, FX diario de la API pública Frankfurter y 400 reseñas sintéticas
  como fuente no estructurada) para responder cómo debería priorizar EverMart
  sus inversiones en inventario, marketing y retención en 2025. El análisis
  desmonta tres supuestos comunes del caso (Power BI preliminar inflado 80×,
  Pareto 20/80 no aplicable, Profit derivado de una constante) y entrega cinco
  recomendaciones accionables respaldadas por una app Plotly Dash interactiva
  con cinco páginas.
---

# 1. Contexto y pregunta de negocio

Global Insights Analytics es una consultora internacional que opera cuatro
unidades verticales (retail, educación, salud y transporte). Este informe se
concentra en **EverMart Online**, su unidad retail de comercio electrónico
B2C con presencia en Norteamérica, Sudamérica, Europa y Asia. La dirección
requirió un dashboard integrado que unificara fuentes dispares para soportar
decisiones tácticas de 2025.

Formulamos la pregunta de negocio de forma *accionable, medible y temporal*
(tres criterios que el material preliminar del equipo no cumplía):

> ¿Qué decisiones de inversión en inventario, marketing y retención debe
> priorizar EverMart Online en 2025 para sostener el liderazgo de Sudamérica,
> cerrar la brecha de ticket promedio en Norteamérica y capitalizar una base
> de clientes atípicamente distribuida (el top 20% sólo concentra 35% del
> revenue, lejos del Pareto clásico)?

Dos decisiones metodológicas antecedieron al análisis:

1. **Corrección del material preliminar.** Una revisión crítica (disponible
   en `revision/01-revision-critica.md`) identificó que el Power BI entregado
   inflaba las ventas ~80× (USD 54.8M reportados vs USD 690K reales),
   la segmentación RFM se aplicaba a transacciones en lugar de clientes,
   y el "Profit" se derivaba artificialmente multiplicando el revenue por 0.30.
2. **Cumplimiento de rúbrica académica.** La versión preliminar operaba con
   tres archivos del mismo dataset de Kaggle (heterogeneidad aparente).
   Añadimos dos fuentes genuinamente distintas: la **API Frankfurter** del
   Banco Central Europeo (datos diarios de FX BRL/EUR/MXN vs USD) y un
   **corpus sintético de 400 reseñas** con sentiment derivado del rating.

# 2. Metodología y fuentes

**Stack.** Python 3.12 + `uv` para gestión de dependencias. Pandas para el ETL,
Plotly Dash para la app interactiva, PyArrow para almacenamiento compacto en
Parquet. El repositorio sigue las convenciones del área `datalab` de Dragon OS:
contratos YAML por fuente en `contracts/`, lógica modular en `app/src/`,
parquets procesados excluidos de git y bundle empaquetado para deploy sin
ETL.

**Fuentes integradas.**

| # | Fuente | Tipo | Volumen | Rol analítico |
|---|--------|------|---------|---------------|
| 1 | `Customers.csv` (Kaggle) | CSV estructurado | 200 clientes | Segmentación demográfica y RFM |
| 2 | `Products.csv` (Kaggle) | CSV estructurado | 100 SKUs | Catálogo y precios |
| 3 | `Transactions.csv` (Kaggle) | CSV estructurado | 1 000 tx 2024 | Fact table |
| 4 | Frankfurter API (ECB) | API REST pública | 257 días 2024 | Contexto cambiario |
| 5 | Reseñas sintéticas top-20 | JSON no estructurado | 400 reseñas | Sentiment analysis |

**Supuestos declarados.** Dado que los CSV no contienen costo unitario,
adoptamos márgenes brutos de categoría como benchmarks de industria:
Books 45%, Clothing 50%, Electronics 18%, Home Decor 40% (Shopify Commerce
Trends 2024; Deloitte Retail Outlook 2024). Asignamos monedas locales por
región como proxy (Sudamérica→BRL, Europa→EUR, Norteamérica/Asia→USD) porque
Frankfurter no incluye COP y los CSV no declaran país específico. Las reseñas
se generaron con semilla fija `seed=42` y plantillas ponderadas por
rating para garantizar reproducibilidad.

**Pipeline ETL.** El script `evermart_dashboard.etl` ejecuta cinco fases:
(a) validación de fuentes contra contratos YAML, (b) merge normalizado
(renombrando `Price` en transacciones para evitar colisión con `Price` del
catálogo), (c) enriquecimiento temporal (Year/Month/Quarter/Weekday),
(d) cálculo de rentabilidad (`Revenue × MarginRate` por categoría) y
(e) atribución RFM a nivel `CustomerID` (no por transacción). El output
maestro queda en `data/processed/dashboard_master.parquet` (76 KB).

# 3. Hallazgos regionales

| Región | Revenue (USD) | Share | Transacciones | Ticket promedio |
|--------|---------------|-------|---------------|-----------------|
| South America | 219 353 | 31.8% | 304 | 722 |
| Europe | 166 255 | 24.1% | 234 | 710 |
| North America | 152 313 | 22.1% | 244 | 624 |
| Asia | 152 075 | 22.0% | 218 | 698 |

**Sudamérica lidera.** Concentra 31.8% del revenue global con el ticket más
alto (USD 722). Tres de las cuatro categorías (Books, Clothing y Electronics)
muestran su mayor facturación allí. La ventaja no es marginal: hay casi
USD 53K de diferencia con la segunda región (Europa).

**Norteamérica es el cuello de botella.** Con 244 transacciones —la segunda
mayor cuenta— genera el revenue más bajo de las cuatro regiones porque su
ticket promedio (USD 624) está USD 98 por debajo del global. La brecha
explica el 80% del gap de revenue entre NA y la región líder. Diagnóstico
preliminar: mix de productos sesgado a Electronics (categoría de menor margen
y menor ticket) y ausencia de upsell estructurado en el checkout.

# 4. Hallazgos de clientes · el Pareto atípico

**Segmentación RFM a nivel CustomerID** (199 clientes únicos):

| Segmento | Clientes | % base |
|----------|----------|--------|
| Lost | 67 | 33.7% |
| Loyal | 40 | 20.1% |
| At-Risk | 35 | 17.6% |
| Champions | 30 | 15.1% |
| Potential | 27 | 13.6% |

**El 33.7% de la base está perdido.** Dos de cada seis clientes llevan más de
un cuartil sin comprar y no cumplen criterios de frequency/monetary mínimos.
Son el objetivo natural de una campaña de reactivación con oferta agresiva.

**Hallazgo contraintuitivo: la base NO cumple Pareto 20/80.** El top 20% de
clientes (39 personas) concentra sólo 35.1% del revenue, no 80%. Para llegar
al 80% acumulado se necesita el 60.8% de la base (121 clientes). La
distribución es mucho más plana que el caso retail típico.

*Implicación estratégica.* La receta "proteger el 20% VIP" —asunción que el
material preliminar del equipo daba por hecho— produciría un retorno limitado
en esta base. La inversión en retención debe ser más generalista: programas
de lealtad que alcancen al tercio medio (Loyal + Potential, 33.7%) tendrán
más impacto incremental que regalos premium al top absoluto.

# 5. Hallazgos de producto y sentiment

**Mix de categoría.** Books lidera en revenue (USD 192K, 27.8%) y en GrossProfit
absoluto (USD 86K), seguido por Electronics (USD 181K pero sólo USD 33K de
profit por el margen del 18%). La narrativa es inequívoca: **Electronics
vende pero no deja**. Cada USD 1 vendido en Electronics aporta 5× menos
margen que el mismo USD 1 en Books o Clothing.

**Sentiment en reseñas.** El corpus sintético (semilla 42, 400 reseñas sobre
los 20 productos top) arroja rating medio 3.81/5 con distribución:
positive 67.3% · neutral 19.5% · negative 13.2%. Un cruce por categoría
muestra que Electronics y Home Decor concentran la proporción más alta de
reseñas negativas, consistente con un segmento donde el cliente tiene
expectativas más altas por el ticket elevado.

Aunque el corpus es sintético y no refleja opinión real, la *técnica*
demuestra la capacidad del pipeline de incorporar NLP a la toma de decisión.
En producción real, se alimentaría con reseñas de Amazon, Trustpilot o
Google Reviews vía scraping o API.

# 6. Contexto macro · exposición cambiaria

**Volatilidad del BRL frente al USD en 2024.** Con 257 días de data de
Frankfurter, el BRL osciló entre 4.85 y 6.29 por USD, una volatilidad del
29.5% sobre el mínimo. Dado que Sudamérica (el 31.8% del revenue) opera
económicamente con BRL como proxy, una depreciación del real del 10% sobre el
USD —escenario ya ocurrido en el segundo semestre de 2024— erosiona el
revenue consolidado en aproximadamente USD 22K si los precios no se ajustan.

**Recomendación de hedge natural.** Diversificar el mix de monedas mediante
pricing dinámico ajustado a un FX promedio móvil de 90 días permitiría
neutralizar entre 40% y 60% de la volatilidad observada. La app incluye la
página `/macro` con el cruce Revenue mensual ↔ BRL/USD para monitoreo
continuo.

# 7. Recomendaciones estratégicas para 2025

1. **Blindar el liderazgo de Sudamérica.** Programa de retención con
   incentivos en moneda local; hedge cambiario trimestral BRL→USD.
   Riesgo priorizado: contracción del real.
2. **Cerrar la brecha de ticket en Norteamérica.** Rebalancear el mix hacia
   Books y Clothing (márgenes 45-50%); implementar upsell contextual en
   checkout. Meta 12 meses: subir ticket promedio de USD 624 a USD 680.
3. **Migrar de "VIP-centric" a retención generalista.** Dado el Pareto
   atípico, abandonar la narrativa del 20/80 y diseñar un programa de
   lealtad escalonado que alcance al 60% central de la base.
4. **Reactivar el 33.7% Lost.** Campaña de winback con oferta agresiva
   (descuento 15-20% sobre Books/Home Decor) dirigida a los 67 clientes
   sin compra en >90 días.
5. **Gestionar Electronics con lógica de volumen, no de margen.** Negociar
   rebates por volumen con proveedores; trasladar parcialmente el esfuerzo
   de marketing hacia categorías de alto margen.

# 8. Limitaciones declaradas

- **Costos reales ausentes.** Los márgenes son benchmarks de industria,
  no costos reales por SKU. En producción esto se levantaría con
  integración ERP.
- **Reseñas sintéticas.** Demuestran la *técnica* de sentiment analysis
  pero no reflejan opinión real. Sesgo de plantilla y de muestreo.
- **Ventana temporal de un año.** Impide CAGR robusto y análisis de
  estacionalidad multi-ciclo.
- **FX sin COP.** Frankfurter no publica el peso colombiano; Colombia queda
  fuera del análisis cambiario explícito.
- **Base de 200 clientes / 1 000 transacciones.** Tamaño modesto: los
  hallazgos RFM y Pareto son direccionales, no definitivos.

# 9. Entregables y reproducibilidad

- **App Plotly Dash multi-página** con filtros interactivos, servida en
  `http://localhost:8050` · gunicorn + Render para URL pública.
- **Código abierto** con `uv sync` reproducible; parquets empaquetados
  permiten deploy sin rerun del ETL.
- **Contratos YAML** por fuente garantizan validación de schema al entrar
  y al salir del pipeline.
- **Este informe** (≤10 páginas) + video demo (5-10 min) + repositorio
  público en GitHub con enlace en página `/` del dashboard.

---

*Trabajo Final · Visualización Avanzada de Datos C2 · Universidad de
Cataluña · 2026. Autores: Jhon Alexander Mosquera Vanegas, Jhon Alexis
Santa Barrero, Jorge Andres Gualdron Garcia y Maria Alejandra Salazar Henao.*
