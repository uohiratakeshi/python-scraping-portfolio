"""
架空のECサイトをローカルで提供するモックサーバー。
Flask で商品一覧ページを3ページ分（計30件）配信する。
"""

import random
from flask import Flask, render_template_string

app = Flask(__name__)

# ─────────────────────────────────────────────
# 商品データの生成（起動時に一度だけ作る）
# ─────────────────────────────────────────────
CATEGORIES = ["ノートPC", "スマートフォン", "タブレット", "イヤホン", "スピーカー",
               "キーボード", "マウス", "モニター", "カメラ", "プリンター"]
BRANDS = ["Nexon", "Lumix", "Stelra", "Vortex", "Arano",
          "Prizma", "Quelo", "Dynex", "Falco", "Orbia"]

random.seed(42)

def generate_products(n: int = 30) -> list[dict]:
    products = []
    for i in range(1, n + 1):
        category = random.choice(CATEGORIES)
        brand = random.choice(BRANDS)
        name = f"{brand} {category} Model-{i:03d}"
        price = random.randint(3, 300) * 1000  # 3,000円〜300,000円
        rating = round(random.uniform(1.0, 5.0), 1)
        review_count = random.randint(0, 2000)
        products.append({
            "id": i,
            "name": name,
            "price": price,
            "rating": rating,
            "review_count": review_count,
        })
    return products

ALL_PRODUCTS = generate_products(30)
PER_PAGE = 10

# ─────────────────────────────────────────────
# HTML テンプレート
# ─────────────────────────────────────────────
PAGE_TEMPLATE = """
<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <title>架空ECサイト - 商品一覧 (ページ {{ page }})</title>
</head>
<body>
  <h1>商品一覧</h1>
  <p>ページ {{ page }} / {{ total_pages }}</p>

  <ul class="product-list">
    {% for product in products %}
    <li class="product-item">
      <span class="product-id">{{ product.id }}</span>
      <span class="product-name">{{ product.name }}</span>
      <span class="product-price">{{ product.price }}</span>
      <span class="product-rating">{{ product.rating }}</span>
      <span class="product-review-count">{{ product.review_count }}</span>
    </li>
    {% endfor %}
  </ul>

  {% if page < total_pages %}
  <a class="next-page" href="/products?page={{ page + 1 }}">次のページ</a>
  {% endif %}
</body>
</html>
"""

# ─────────────────────────────────────────────
# ルーティング
# ─────────────────────────────────────────────
@app.route("/")
def index():
    return '<a href="/products?page=1">商品一覧へ</a>'


@app.route("/products")
def products():
    from flask import request, abort

    try:
        page = int(request.args.get("page", 1))
    except ValueError:
        abort(400)

    total_pages = len(ALL_PRODUCTS) // PER_PAGE
    if page < 1 or page > total_pages:
        abort(404)

    start = (page - 1) * PER_PAGE
    end = start + PER_PAGE
    page_products = ALL_PRODUCTS[start:end]

    return render_template_string(
        PAGE_TEMPLATE,
        products=page_products,
        page=page,
        total_pages=total_pages,
    )


if __name__ == "__main__":
    print("モックサーバーを起動します → http://127.0.0.1:5001")
    app.run(debug=False, port=5001)
