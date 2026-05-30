import json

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
        self.conn.autocommit = True

    def __enter__(self):
        """
        Вход в контекст менеджера.
        """
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """
        Выход из контекст-менеджера, закрытие соединения.
        """
        self.close()

    def insert_country(self, name, lat, lon, bounding_box):
        """
        Вставляет новую страну в таблицу или обновляет её, если уже существует.

        Args:
            name (str): Название страны.
            lat (float): Широта.
            lon (float): Долгота.
            bounding_box (dict): Ограничивающая рамка (минимальные и максимальные широта и долгота).

        Returns:
            int или None: ID вставленной или обновленной страны или None при ошибке.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO countries (name, lat, lon, bounding_box)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (name) DO UPDATE
                    SET lat = EXCLUDED.lat, lon = EXCLUDED.lon, bounding_box = EXCLUDED.bounding_box
                    RETURNING id
                """,
                    (name, lat, lon, json.dumps(bounding_box)),
                )
                return cur.fetchone()[0]
        except psycopg2.Error as e:
            print(f"Ошибка вставки страны: {e}")
            return None

    def insert_aeroplane(self, flight, country_id):
        """
        Вставляет или обновляет информацию о самолете.

        Args:
            flight (dict): Данные о самолете.
            country_id (int): ID страны, связанной с самолетом.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO aeroplanes (
                        icao24, callsign, origin_country, time_position,
                        last_contact, longitude, latitude, baro_altitude,
                        on_ground, velocity, true_track, country_id
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (icao24) DO UPDATE SET
                        callsign = EXCLUDED.callsign,
                        origin_country = EXCLUDED.origin_country,
                        time_position = EXCLUDED.time_position,
                        last_contact = EXCLUDED.last_contact,
                        longitude = EXCLUDED.longitude,
                        latitude = EXCLUDED.latitude,
                        baro_altitude = EXCLUDED.baro_altitude,
                        on_ground = EXCLUDED.on_ground,
                        velocity = EXCLUDED.velocity,
                        true_track = EXCLUDED.true_track,
                        country_id = EXCLUDED.country_id
                """,
                    (
                        flight["icao24"],
                        flight["callsign"],
                        flight["origin_country"],
                        flight["time_position"],
                        flight["last_contact"],
                        flight["longitude"],
                        flight["latitude"],
                        flight["baro_altitude"],
                        flight["on_ground"],
                        flight["velocity"],
                        flight["true_track"],
                        country_id,
                    ),
                )
        except psycopg2.Error as e:
            print(f"Ошибка вставки самолета {flight.get('icao24')}: {e}")

    def get_countries_and_aeroplanes_count(self):
        """
        Получает список стран с количеством связанных самолетов.

        Returns:
            list: Список кортежей (название страны, количество самолетов).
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
        Получает все записи о самолетах.

        Returns:
            list: Список всех самолетов.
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
