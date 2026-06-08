"""샘플 SQLite DB를 생성합니다."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def main() -> None:
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    db_path = data_dir / "sample.db"

    if db_path.exists():
        print(f"이미 존재합니다: {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE categories (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL
        );

        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            order_date TEXT NOT NULL,
            amount REAL NOT NULL
        );

        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );

        INSERT INTO categories (id, name) VALUES
            (1, '전자기기'),
            (2, '의류'),
            (3, '도서');

        INSERT INTO products (id, name, category_id, price) VALUES
            (1, '노트북', 1, 1200000),
            (2, '스마트폰', 1, 900000),
            (3, '티셔츠', 2, 25000),
            (4, '청바지', 2, 55000),
            (5, '데이터 분석 입문', 3, 28000);

        INSERT INTO orders (id, order_date, amount) VALUES
            (1, '2025-01-05', 1225000),
            (2, '2025-01-18', 900000),
            (3, '2025-02-02', 80000),
            (4, '2025-02-14', 1200000),
            (5, '2025-03-01', 28000),
            (6, '2025-03-20', 110000);

        INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES
            (1, 1, 1, 1, 1200000),
            (2, 1, 3, 1, 25000),
            (3, 2, 2, 1, 900000),
            (4, 3, 3, 2, 25000),
            (5, 3, 4, 1, 30000),
            (6, 4, 1, 1, 1200000),
            (7, 5, 5, 1, 28000),
            (8, 6, 4, 2, 55000);
        """
    )

    conn.commit()
    conn.close()
    print(f"샘플 DB 생성 완료: {db_path}")


if __name__ == "__main__":
    main()
