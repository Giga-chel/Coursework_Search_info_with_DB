import psycopg2
from src.config import DB_CONFIG

class DBManager:
    """
    Класс для управления подключением и выполнением запросов к базе данных.
    """

    def __init__(self):
        """
        Инициализация соединения с базой данных.
        """
        self.conn = psycopg2.connect(**DB_CONFIG)

    def get_countries_and_aeroplanes_count(self):
        """
        Получает список стран с количеством связанных самолетов.

        Returns:
            list: Список кортежей (название страны, количество самолетов)
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, COUNT(a.icao24)
                FROM countries c
                LEFT JOIN aeroplanes a ON a.country_id = c.id
                GROUP BY c.name
            """)
            return cur.fetchall()

    def get_all_aeroplanes(self):
        """
        Получает всех самолетов из таблицы.

        Returns:
            list: Список всех записей о самолетах.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT * FROM aeroplanes")
            return cur.fetchall()
