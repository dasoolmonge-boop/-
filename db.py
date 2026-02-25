import sqlite3
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

DB_NAME = "flower_shop.db"


async def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Таблица букетов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bouquets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price INTEGER NOT NULL,
            description TEXT,
            photo_id TEXT NOT NULL,
            is_available INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Таблица заказов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bouquet_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (bouquet_id) REFERENCES bouquets (id)
        )
    ''')

    conn.commit()
    conn.close()
    logger.info("Database initialized")


async def get_bouquet(bouquet_id: int):
    """Получить информацию о конкретном букете"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, price, description, photo_id FROM bouquets WHERE id = ? AND is_available = 1",
        (bouquet_id,)
    )
    result = cursor.fetchone()
    conn.close()
    return result


async def get_available_bouquets():
    """Получить все доступные букеты"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, price, description, photo_id FROM bouquets WHERE is_available = 1 ORDER BY created_at DESC"
    )
    results = cursor.fetchall()
    conn.close()
    return results


async def get_all_bouquets_for_admin():
    """Получить все букеты для админа (включая недоступные)"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, price, description, photo_id, is_available FROM bouquets ORDER BY created_at DESC"
    )
    results = cursor.fetchall()
    conn.close()
    return results


async def get_bouquet_info(bouquet_id: int):
    """Получить детальную информацию о букете"""
    return await get_bouquet(bouquet_id)


async def get_bouquets_by_ids(bouquet_ids: list):
    """Получить информацию о нескольких букетах по их ID"""
    if not bouquet_ids:
        return []

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    placeholders = ','.join(['?'] * len(bouquet_ids))
    cursor.execute(
        f"SELECT id, name, price, description, photo_id FROM bouquets WHERE id IN ({placeholders}) AND is_available = 1",
        bouquet_ids
    )
    results = cursor.fetchall()
    conn.close()
    return results


async def add_bouquet(name: str, price: int, description: str, photo_id: str):
    """Добавить новый букет"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO bouquets (name, price, description, photo_id) VALUES (?, ?, ?, ?)",
        (name, price, description, photo_id)
    )
    conn.commit()
    conn.close()
    logger.info(f"Bouquet added: {name}")


async def update_bouquet(bouquet_id: int, name=None, price=None, description=None, photo_id=None):
    """Обновить информацию о букете"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    updates = []
    params = []

    if name:
        updates.append("name = ?")
        params.append(name)
    if price:
        updates.append("price = ?")
        params.append(price)
    if description:
        updates.append("description = ?")
        params.append(description)
    if photo_id:
        updates.append("photo_id = ?")
        params.append(photo_id)

    if updates:
        query = f"UPDATE bouquets SET {', '.join(updates)} WHERE id = ?"
        params.append(bouquet_id)
        cursor.execute(query, params)
        conn.commit()

    conn.close()
    logger.info(f"Bouquet {bouquet_id} updated")


async def delete_bouquet(bouquet_id: int):
    """Удалить букет"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM bouquets WHERE id = ?", (bouquet_id,))
    conn.commit()
    conn.close()
    logger.info(f"Bouquet {bouquet_id} deleted")


async def create_order(bouquet_id: int, customer_name: str, phone: str, address: str):
    """Создать новый заказ"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO orders (bouquet_id, customer_name, phone, address) VALUES (?, ?, ?, ?)",
        (bouquet_id, customer_name, phone, address)
    )
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()
    logger.info(f"Order {order_id} created for bouquet {bouquet_id}")
    return order_id


async def get_active_orders():
    """Получить активные заказы"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, bouquet_id, customer_name, phone, address, created_at, status FROM orders WHERE status = 'active' ORDER BY created_at DESC"
    )
    results = cursor.fetchall()
    conn.close()
    return results


async def get_completed_orders():
    """Получить выполненные заказы"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, bouquet_id, customer_name, phone, address, created_at, completed_at, status FROM orders WHERE status = 'completed' ORDER BY completed_at DESC"
    )
    results = cursor.fetchall()
    conn.close()
    return results


async def complete_order(order_id: int):
    """Отметить заказ как выполненный"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE orders SET status = 'completed', completed_at = CURRENT_TIMESTAMP WHERE id = ?",
        (order_id,)
    )
    conn.commit()
    conn.close()
    logger.info(f"Order {order_id} completed")


async def mark_bouquet_as_unavailable(bouquet_id: int):
    """Отметить букет как недоступный"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE bouquets SET is_available = 0 WHERE id = ?",
        (bouquet_id,)
    )
    conn.commit()
    conn.close()
    logger.info(f"Bouquet {bouquet_id} marked as unavailable")


async def restore_all_bouquets():
    """Восстановить все букеты (сделать доступными)"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE bouquets SET is_available = 1")
    conn.commit()
    conn.close()
    logger.info("All bouquets restored")