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
