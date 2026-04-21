"""Fuente 3 · Reseñas sintéticas con sentiment para top 20 productos.

Dato NO ESTRUCTURADO (texto libre) · cumple requisito de heterogeneidad de la rúbrica.

Metodología declarada en contracts/05-reviews-synthetic.yml:
- 20 productos top por Revenue
- Por producto: ~20 reseñas con distribución de rating ponderada por category_bias
- Textos: plantillas parametrizadas por rating
- Sentiment derivado del rating
- Seed fijo 42 para reproducibilidad
"""

from __future__ import annotations

import json
import random

import pandas as pd

from evermart_dashboard import config

SEED = 42

# Plantillas por rating · combinaciones realistas que suenan a reseñas reales
TEMPLATES: dict[int, list[str]] = {
    5: [
        "Excelente {attr}. Superó mis expectativas, lo recomiendo al 100%.",
        "Compra acertada. El {product} es de altísima calidad y llegó antes de lo previsto.",
        "Lo mejor que he comprado este año. Vale cada peso.",
        "Calidad premium. Volvería a comprarlo sin dudar.",
        "Muy satisfecho con el {product}. Entrega impecable y producto tal cual la descripción.",
    ],
    4: [
        "Buen producto. Algunos detalles mejorables pero cumple.",
        "Cumple con lo esperado. La {attr} podría ser mejor pero vale la pena.",
        "Contento con la compra. Precio justo para lo que ofrece.",
        "Me gusta, aunque esperaba un poco más de {attr}.",
        "Producto sólido, recomendado si buscas relación precio-calidad.",
    ],
    3: [
        "Cumple básico. No es excepcional pero tampoco decepciona.",
        "Regular. La {attr} está bien pero el empaque llegó maltratado.",
        "Ni fu ni fa. Hace lo que promete sin brillar.",
        "Aceptable. Hay mejores opciones por el mismo precio.",
        "Producto correcto pero nada memorable.",
    ],
    2: [
        "Me decepcionó. La {attr} no corresponde a lo descrito.",
        "Mala experiencia. Llegó con defectos y el soporte fue lento.",
        "No lo recomiendo. La calidad deja mucho que desear.",
        "Esperaba más. {attr} por debajo del promedio para el precio.",
        "Problemas desde el primer uso. No volvería a comprarlo.",
    ],
    1: [
        "Pésimo. Se dañó a los pocos días, total pérdida de dinero.",
        "Terrible. {attr} defectuosa, estoy pidiendo reembolso.",
        "No sirve. La peor compra del año, evitar a toda costa.",
        "Desastroso. Llegó roto y el vendedor ignora mis mensajes.",
        "Muy mala calidad. No recomiendo este {product} a nadie.",
    ],
}

ATTRIBUTES_BY_CATEGORY: dict[str, list[str]] = {
    "Books": ["edición", "encuadernación", "impresión", "traducción", "historia"],
    "Clothing": ["tela", "costura", "talla", "color", "durabilidad"],
    "Electronics": ["batería", "pantalla", "calidad de sonido", "interfaz", "ergonomía"],
    "Home Decor": ["acabado", "material", "diseño", "tamaño", "estabilidad"],
}

# Sesgo de satisfacción por categoría · patrones observados en retail
CATEGORY_RATING_DIST: dict[str, list[float]] = {
    # P(rating=1), P(r=2), P(r=3), P(r=4), P(r=5)
    "Books": [0.02, 0.05, 0.15, 0.38, 0.40],
    "Clothing": [0.05, 0.10, 0.20, 0.35, 0.30],
    "Electronics": [0.08, 0.12, 0.18, 0.32, 0.30],
    "Home Decor": [0.04, 0.08, 0.18, 0.35, 0.35],
}


def rating_to_sentiment(rating: int) -> str:
    if rating >= 4:
        return "positive"
    if rating == 3:
        return "neutral"
    return "negative"


def generate_review(
    rng: random.Random,
    product_id: str,
    product_name: str,
    category: str,
    customer_id: str,
    review_id: str,
) -> dict:
    dist = CATEGORY_RATING_DIST[category]
    rating = rng.choices([1, 2, 3, 4, 5], weights=dist, k=1)[0]
    template = rng.choice(TEMPLATES[rating])
    attr = rng.choice(ATTRIBUTES_BY_CATEGORY[category])
    text = template.format(product=product_name, attr=attr)

    # Fecha aleatoria en 2024
    day = rng.randint(1, 365)
    review_date = (pd.Timestamp("2024-01-01") + pd.Timedelta(days=day - 1)).strftime("%Y-%m-%d")

    return {
        "review_id": review_id,
        "product_id": product_id,
        "customer_id": customer_id,
        "rating": rating,
        "review_text": text,
        "review_date": review_date,
        "sentiment": rating_to_sentiment(rating),
        "verified_purchase": rng.random() > 0.15,  # 85% verificadas
    }


def generate_all(reviews_per_product: int = 20) -> list[dict]:
    """Generar reseñas sintéticas para los top 20 productos del master."""
    rng = random.Random(SEED)

    master = pd.read_parquet(config.MASTER_OUTPUT)

    # Top 20 productos por Revenue
    top_products = (
        master.groupby(["ProductID", "ProductName", "Category"], observed=True)["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(20)
        .reset_index()
    )

    # Customer IDs disponibles (para asignar reseñas a clientes existentes)
    customer_ids = master["CustomerID"].unique().tolist()

    reviews: list[dict] = []
    review_counter = 1
    for _, row in top_products.iterrows():
        for _ in range(reviews_per_product):
            customer_id = rng.choice(customer_ids)
            review_id = f"R{review_counter:05d}"
            review_counter += 1
            reviews.append(
                generate_review(
                    rng=rng,
                    product_id=row["ProductID"],
                    product_name=row["ProductName"],
                    category=row["Category"],
                    customer_id=customer_id,
                    review_id=review_id,
                )
            )
    return reviews


def run() -> pd.DataFrame:
    """Generar y persistir las reseñas · JSON crudo + Parquet procesado."""
    config.DATA_RAW.mkdir(parents=True, exist_ok=True)
    config.DATA_PROCESSED.mkdir(parents=True, exist_ok=True)

    reviews = generate_all()

    with config.REVIEWS_RAW.open("w", encoding="utf-8") as f:
        json.dump(reviews, f, ensure_ascii=False, indent=2)

    df = pd.DataFrame(reviews)
    df["review_date"] = pd.to_datetime(df["review_date"])
    df.to_parquet(config.REVIEWS_PROCESSED, index=False, compression="snappy")

    print(f"[reviews] {len(df)} reseñas sintéticas generadas")
    print(f"[reviews] Distribución de sentiment:")
    print(df["sentiment"].value_counts())
    print(f"[reviews] Rating promedio global: {df['rating'].mean():.2f}")
    print(f"[reviews] Raw:       {config.REVIEWS_RAW}")
    print(f"[reviews] Parquet:   {config.REVIEWS_PROCESSED}")
    return df


def main() -> None:
    run()


if __name__ == "__main__":
    main()
