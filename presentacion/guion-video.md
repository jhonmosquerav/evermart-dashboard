# Guion · Video demo EverMart Online · 7-8 min

**Objetivo.** Demostrar la app Plotly Dash cumpliendo los 4 requisitos de
rúbrica: pregunta de negocio, ≥3 fuentes heterogéneas, ≥5 visualizaciones
interactivas con KPIs y segmentadores, narrativa de conclusiones.

**Tono.** Profesional, pausado, con analogía cotidiana de apertura (estilo
editorial Jhon Mosquera).

---

## 00:00–00:45 · Apertura con historia real (cold open)

*[Pantalla: logo Global Insights Analytics + tipografía sobria]*

> "Imagina que eres el gerente de EverMart Online y a las 7 de la mañana
> te dicen que las ventas del trimestre cayeron 12% en Norteamérica.
> Tu primer instinto es mirar el dashboard. Pero descubres que el dashboard
> infla las ventas ochenta veces, que el margen está calculado multiplicando
> por una constante, y que lo que llaman 'segmentación de clientes' en
> realidad segmenta transacciones. Esa es la situación real que encontré
> en el material preliminar de este proyecto. Hoy les muestro cómo lo
> reconstruimos desde cero."

## 00:45–01:30 · Pregunta de negocio + caso

*[Pantalla: slide con el texto de la business question]*

> "El caso es Global Insights Analytics, una consultora internacional con
> unidades en retail, educación, salud y transporte. Nos enfocamos en
> EverMart Online, su unidad retail de e-commerce B2C con presencia en
> cuatro regiones. La pregunta de negocio: ¿qué decisiones de inversión
> en inventario, marketing y retención debe priorizar EverMart en 2025
> para sostener el liderazgo de Sudamérica, cerrar la brecha de ticket
> en Norteamérica y capitalizar una base de clientes atípicamente
> distribuida? Y digo atípica porque —adelanto— el 20/80 clásico no se
> cumple aquí."

## 01:30–02:30 · Las 5 fuentes integradas

*[Pantalla: tabla de las 5 fuentes del informe]*

> "Integramos cinco fuentes heterogéneas, más del triple del mínimo que
> pide la rúbrica. Tres CSV estructurados del dataset de Kaggle:
> clientes, productos y transacciones. Una API pública, Frankfurter
> del Banco Central Europeo, con 257 días de tipo de cambio del real
> brasileño, el euro y el peso mexicano frente al dólar. Y una fuente
> no estructurada: un corpus sintético de 400 reseñas generado con
> semilla fija para reproducibilidad, con sentiment derivado del rating.
> Todo esto orquestado con pandas y pyarrow bajo contratos YAML que
> validan schema de entrada y salida."

## 02:30–04:30 · Demo en vivo de la app

*[Pantalla: cambiar a navegador con la app en http://localhost:8050]*

**Home (30s)** · "Aquí el resumen ejecutivo. USD 690 mil en revenue total,
38% de margen bruto ponderado, 199 clientes activos. La curva mensual
muestra julio como pico con USD 71 mil, y noviembre como valle."

**Regional (40s)** · "Voy a filtrar sólo Books y Clothing para los
primeros tres trimestres del año. [demo slider y dropdown] Los KPIs
y los tres gráficos se actualizan en tiempo real. Aquí está claro el
liderazgo sudamericano y la brecha de ticket norteamericano, USD 98
por debajo del promedio global."

**Clientes (30s)** · "Segmentación RFM correcta, a nivel CustomerID.
30 Champions, 67 Lost. Pero lo más interesante es esta curva de Pareto:
el 20/80 no se cumple. El top 20% de clientes sólo concentra 35% del
revenue. Para llegar al 80% necesitamos el 60.8% de la base. Implicación
de negocio directa: la retención generalista pesa más que proteger al
VIP aislado."

**Productos (30s)** · "Top 20 productos por revenue con sentiment
incorporado. Aquí el scatter muestra que los productos mejor calificados
no siempre son los de mayor revenue —correlación débil— lo cual contradice
la intuición típica."

**Macro (20s)** · "Y la página de contexto cambiario: el real brasileño
tuvo 29.5% de volatilidad en 2024. Dado que Sudamérica es el 32% del
revenue, esto es exposición material que justifica hedge trimestral."

## 04:30–06:00 · Hallazgos y recomendaciones

*[Pantalla: slide con las 5 recomendaciones]*

> "Cinco recomendaciones para 2025. Uno: blindar el liderazgo sudamericano
> con incentivos en moneda local y hedge cambiario. Dos: cerrar la brecha
> norteamericana rebalanceando mix hacia Books y Clothing (márgenes
> 45-50%). Tres: migrar de VIP-centric a retención generalista porque la
> base es plana. Cuatro: reactivar los 67 clientes Lost con campaña de
> winback. Cinco: gestionar Electronics con lógica de volumen porque el
> margen de 18% no deja espacio."

## 06:00–07:00 · Limitaciones y cierre

*[Pantalla: slide con limitaciones]*

> "Soy explícito con los supuestos y limitaciones. Los márgenes son
> benchmarks de industria —Shopify 2024, Deloitte 2024— no costos reales.
> Las reseñas son sintéticas, demuestran la técnica pero no la opinión.
> La ventana es sólo 2024, sin estacionalidad multi-año. La base es
> modesta, 200 clientes. Los hallazgos son direccionales."

> "El código está en GitHub, la app desplegada en Render, el informe en
> PDF de diez páginas adjunto. Todo reproducible con `uv sync` y
> `uv run evermart-app`. Gracias por el espacio."

---

## Shots list (para grabación)

1. Intro sobria con logo (0-10s)
2. Pantalla slide business question (10-45s)
3. Slide fuentes (45s-1:30)
4. Pantalla browser con `/` home (1:30-2:00)
5. Pantalla browser con `/regional` + interacción con filtros (2:00-2:40)
6. Pantalla browser con `/clientes` + pointer a curva Pareto (2:40-3:10)
7. Pantalla browser con `/productos` (3:10-3:40)
8. Pantalla browser con `/macro` (3:40-4:00)
9. Slide recomendaciones (4:00-6:00)
10. Slide limitaciones + cierre (6:00-7:00)

## Software de grabación sugerido

- OBS Studio (gratis, Windows) · captura pantalla + webcam PiP
- Audio: cualquier USB con Audacity para noise reduction
- Edición: DaVinci Resolve gratis o CapCut PC

## Formato entrega

- MP4 1080p 30fps, ≤250 MB, pista de audio AAC 128 kbps
- Subido a YouTube (unlisted) + link en repositorio GitHub
