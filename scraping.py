"""
架空ECサイト（mock_server.py）から商品情報をスクレイピングし、
output.csv に保存するスクリプト。

使用ライブラリ: requests, beautifulsoup4
対象URL       : http://127.0.0.1:5001/products?page=1〜3
"""

import csv
import logging
import time
from dataclasses import dataclass, fields
from typing import Optional

import requests
from bs4 import BeautifulSoup

# ─────────────────────────────────────────────
# 設定
# ─────────────────────────────────────────────
BASE_URL = "http://127.0.0.1:5001/products"
OUTPUT_FILE = "output.csv"
REQUEST_INTERVAL = 1        # リクエスト間隔（秒）
REQUEST_TIMEOUT = 10        # タイムアウト（秒）
TOTAL_PAGES = 3

# ─────────────────────────────────────────────
# ログ設定（コンソールにINFO以上を出力）
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# データクラス：1商品分の情報を保持する
# ─────────────────────────────────────────────
@dataclass
class Product:
    id: int
    name: str
    price: int
    rating: float
    review_count: int


# ─────────────────────────────────────────────
# HTMLの取得
# ─────────────────────────────────────────────
def fetch_page(page: int) -> Optional[str]:
    """
    指定ページのHTMLを取得して返す。
    通信エラーやHTTPエラーが発生した場合は None を返す。
    """
    url = f"{BASE_URL}?page={page}"
    try:
        logger.info(f"ページ {page} を取得中: {url}")
        response = requests.get(url, timeout=REQUEST_TIMEOUT)
        # 4xx / 5xx はここで例外に変換する
        response.raise_for_status()
        return response.text
    except requests.exceptions.ConnectionError:
        logger.error(f"ページ {page}: サーバーに接続できませんでした。mock_server.py が起動しているか確認してください。")
    except requests.exceptions.Timeout:
        logger.error(f"ページ {page}: リクエストがタイムアウトしました。")
    except requests.exceptions.HTTPError as e:
        logger.error(f"ページ {page}: HTTPエラーが発生しました ({e})。")
    except requests.exceptions.RequestException as e:
        logger.error(f"ページ {page}: 予期しない通信エラーが発生しました ({e})。")
    return None


# ─────────────────────────────────────────────
# HTML のパース
# ─────────────────────────────────────────────
def parse_products(html: str, page: int) -> list[Product]:
    """
    HTML文字列から商品情報を抽出し、Product のリストを返す。
    各要素のパースに失敗した場合はその商品をスキップする。
    """
    soup = BeautifulSoup(html, "html.parser")
    items = soup.select("li.product-item")

    if not items:
        logger.warning(f"ページ {page}: 商品要素が見つかりませんでした。HTMLの構造を確認してください。")
        return []

    products: list[Product] = []

    for item in items:
        try:
            product_id   = int(item.select_one(".product-id").text.strip())
            name         = item.select_one(".product-name").text.strip()
            price        = int(item.select_one(".product-price").text.strip())
            rating       = float(item.select_one(".product-rating").text.strip())
            review_count = int(item.select_one(".product-review-count").text.strip())

            products.append(Product(
                id=product_id,
                name=name,
                price=price,
                rating=rating,
                review_count=review_count,
            ))
        except (AttributeError, ValueError) as e:
            # 要素の取得や型変換に失敗した場合はスキップしてログに残す
            logger.warning(f"ページ {page}: 1件のパースに失敗しました（{e}）。スキップします。")

    logger.info(f"ページ {page}: {len(products)} 件を取得しました。")
    return products


# ─────────────────────────────────────────────
# CSV への保存
# ─────────────────────────────────────────────
def save_to_csv(products: list[Product], filepath: str) -> None:
    """
    Product のリストを CSV ファイルに保存する。
    ヘッダー行には Product のフィールド名を使用する。
    """
    if not products:
        logger.warning("保存する商品データがありません。CSV は作成されませんでした。")
        return

    # dataclass のフィールド名をヘッダーとして使用
    header = [f.name for f in fields(Product)]

    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        for product in products:
            writer.writerow({
                "id": product.id,
                "name": product.name,
                "price": product.price,
                "rating": product.rating,
                "review_count": product.review_count,
            })

    logger.info(f"合計 {len(products)} 件を {filepath} に保存しました。")


# ─────────────────────────────────────────────
# メイン処理
# ─────────────────────────────────────────────
def main() -> None:
    all_products: list[Product] = []

    for page in range(1, TOTAL_PAGES + 1):
        # ページHTMLを取得（失敗した場合はスキップ）
        html = fetch_page(page)
        if html is None:
            logger.warning(f"ページ {page}: 取得に失敗したためスキップします。")
        else:
            products = parse_products(html, page)
            all_products.extend(products)

        # 最終ページ以外は待機（サーバー負荷への配慮）
        if page < TOTAL_PAGES:
            logger.info(f"{REQUEST_INTERVAL} 秒待機します...")
            time.sleep(REQUEST_INTERVAL)

    # 全ページのデータをCSVに保存
    save_to_csv(all_products, OUTPUT_FILE)


if __name__ == "__main__":
    main()
