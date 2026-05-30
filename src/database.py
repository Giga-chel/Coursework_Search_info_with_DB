import psycopg2

from src.config import DB_CONFIG


def create_tables():
    """
    Создает таблицы 'countries' и 'aeroplanes' в базе данных PostgreSQL,
    если их еще нет.
    """
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    # Создание таблицы для стран
    cur.execute("""
        CREATE TABLE IF NOT EXISTS countries (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL,
            lat FLOAT NOT NULL,
            lon FLOAT NOT NULL,
            bounding_box JSONB NOT NULL
        )
    """)

    # Создание таблицы для самолетов
    cur.execute("""
        CREATE TABLE IF NOT EXISTS aeroplanes (
            icao24 VARCHAR(6) PRIMARY KEY,
            callsign VARCHAR(10),
            origin_country VARCHAR(100),
            time_position TIMESTAMP,
            last_contact TIMESTAMP,
            longitude FLOAT,
            latitude FLOAT,
            baro_altitude FLOAT,
            on_ground BOOLEAN,
            velocity FLOAT,
            true_track FLOAT,
            country_id INTEGER REFERENCES countries(id) ON DELETE SET NULL,
            updated_at TIMESTAMP DEFAULT NOW()
        )
    """)

    conn.commit()
    cur.close()
    conn.close()