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

    def get_avg_speed(self):
        """
        Вычисляет среднюю скорость самолетов.

        Returns:
            float: Средняя скорость или 0.0, если данных нет.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL")
            result = cur.fetchone()[0]
            return result if result else 0.0

    def get_aeroplanes_with_higher_speed(self):
        """
        Получает список самолетов со скоростью выше средней.

        Returns:
            list: Список самолетов со скоростью выше средней.
        """
        avg_speed = self.get_avg_speed()
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM aeroplanes WHERE velocity > %s AND velocity IS NOT NULL
            """,
                (avg_speed,),
            )
            return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword):
        """
        Ищет самолеты по ключевому слову в callsign.

        Args:
            keyword (str): Ключевое слово для поиска.

        Returns:
            list: Список подходящих самолетов.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                """
                SELECT * FROM aeroplanes WHERE callsign ILIKE %s
            """,
                (f"%{keyword}%",),
            )
            return cur.fetchall()

    def close(self):
        """
        Закрывает соединение с базой данных.
        """
        self.conn.close()
