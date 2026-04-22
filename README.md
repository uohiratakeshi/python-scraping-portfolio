# Python Scraping Sample

requests と BeautifulSoup4 を使った Web スクレイピングのサンプルプロジェクトです。
Flask で立ち上げたモックの EC サイトから商品情報を取得し、CSV ファイルへ保存します。

---

## 概要

| ファイル | 役割 |
|---|---|
| `mock_server.py` | Flask 製のモック EC サイト（商品一覧 3 ページ / 計 30 件） |
| `scraping.py` | モックサイトからデータを取得して `output.csv` に保存 |
| `output.csv` | スクレイピング結果（実行後に生成される） |

---

## 使用ライブラリ

| ライブラリ | 用途 |
|---|---|
| [Flask](https://flask.palletsprojects.com/) | モックサーバーの構築 |
| [requests](https://requests.readthedocs.io/) | HTTP リクエスト |
| [beautifulsoup4](https://www.crummy.com/software/BeautifulSoup/) | HTML パース |

### インストール

```bash
pip install flask requests beautifulsoup4
```

---

## 実行手順

### 1. モックサーバーを起動する

```bash
python mock_server.py
```

起動後、ターミナルに以下のようなメッセージが表示されます。

```
モックサーバーを起動します → http://127.0.0.1:5001
```

ブラウザで `http://127.0.0.1:5001/products?page=1` を開くと、商品一覧を確認できます。

### 2. スクレイピングを実行する（別ターミナルで）

```bash
python scraping.py
```

実行ログのサンプル:

```
2026-04-21 12:00:00 [INFO] ページ 1 を取得中: http://127.0.0.1:5001/products?page=1
2026-04-21 12:00:00 [INFO] ページ 1: 10 件を取得しました。
2026-04-21 12:00:00 [INFO] 1 秒待機します...
2026-04-21 12:00:01 [INFO] ページ 2 を取得中: http://127.0.0.1:5001/products?page=2
2026-04-21 12:00:01 [INFO] ページ 2: 10 件を取得しました。
2026-04-21 12:00:01 [INFO] 1 秒待機します...
2026-04-21 12:00:02 [INFO] ページ 3 を取得中: http://127.0.0.1:5001/products?page=3
2026-04-21 12:00:02 [INFO] ページ 3: 10 件を取得しました。
2026-04-21 12:00:02 [INFO] 合計 30 件を output.csv に保存しました。
```

---

## output.csv の出力サンプル

スクレイピング完了後、プロジェクト直下に `output.csv` が生成されます。

| id | name | price | rating | review_count |
|---|---|---|---|---|
| 1 | Vortex ノートPC Model-001 | 147000 | 4.2 | 318 |
| 2 | Quelo スマートフォン Model-002 | 63000 | 3.7 | 85 |
| 3 | Prizma タブレット Model-003 | 29000 | 4.8 | 1204 |
| ... | ... | ... | ... | ... |
| 30 | Nexon モニター Model-030 | 81000 | 2.9 | 47 |

### カラム説明

| カラム名 | 型 | 説明 |
|---|---|---|
| `id` | int | 商品ID |
| `name` | str | 商品名（ブランド名 + カテゴリ + モデル番号） |
| `price` | int | 価格（円） |
| `rating` | float | 評価スコア（1.0〜5.0） |
| `review_count` | int | レビュー件数 |

---

## ポイント

- **1リクエストごとに `sleep(1)`** を挿入し、サーバーへの負荷を抑える
- **エラー時はスキップ＆ログ出力**で、一部ページの失敗が全体に影響しない設計
- **`dataclass`** で取得データを構造化し、型安全に扱う
- コメントはすべて日本語で記述

---

## ディレクトリ構成

```
python-scraping-portfolio/
├── mock_server.py   # モックECサイト（Flaskサーバー）
├── scraping.py      # スクレイピングスクリプト
├── output.csv       # 出力結果（実行後に生成）
└── README.md
```
