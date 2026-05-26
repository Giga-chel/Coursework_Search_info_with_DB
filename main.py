# Исходные данные для заполнения таблиц
import csv
import psycopg2

with open('customers_data.csv', newline='') as file:
    customers_data = [row for row in csv.reader(file) if row and 'customer_id' not in row]

with open('employees_data.csv', newline='') as file:
    employees_data = [row for row in csv.reader(file) if row and 'first_name' not in row]

with open('orders_data.csv', newline='') as file:
    orders_data = [row for row in csv.reader(file) if row and 'order_id' not in row]

# Импортируйте библиотеку psycopg2

# Создайте подключение к базе данных
conn = psycopg2.connect(
    host="sql_db",
    database="analysis",
    user="simple",
    password="qweasd963"
)


# Открытие курсора
cur = conn.cursor()

# Не меняйте и не удаляйте эти строки - они нужны для проверки
cur.execute("create schema if not exists itresume18767;")
cur.execute("SET search_path TO itresume18767;")
cur.execute("DROP TABLE IF EXISTS orders")
cur.execute("DROP TABLE IF EXISTS customers")
cur.execute("DROP TABLE IF EXISTS employees")


# Ниже напишите код запросов для создания таблиц
cur.execute("""
    CREATE TABLE customers (
        customer_id VARCHAR(5) NOT NULL PRIMARY KEY,
        company_name VARCHAR(100) NOT NULL,
        contact_name VARCHAR(100) NOT NULL
    )
""")

cur.execute("""
    CREATE TABLE employees (
        employee_id INTEGER NOT NULL PRIMARY KEY,
        first_name VARCHAR(25) NOT NULL,
        last_name VARCHAR(35) NOT NULL,
        title VARCHAR(100) NOT NULL,
        birth_date DATE NOT NULL,
        notes TEXT
    )
""")

cur.execute("""
    CREATE TABLE orders (
        order_id INTEGER NOT NULL,
        customer_id VARCHAR(5) NOT NULL REFERENCES customers(customer_id),
        employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
        order_date DATE NOT NULL,
        ship_city VARCHAR(100) NOT NULL
    )
""")

# Зафиксируйте изменения в базе данных
conn.commit()

#Теперь приступаем к операциям вставок данных
# Запустите цикл по списку customers_data и выполните запрос формата
# INSERT INTO itresume3270.table (column1, column2, ...) VALUES (%s, %s, ...) returning ", data)
# В конце каждого INSERT-запроса обязательно должен быть оператор returning

for row in customers_data:
    cur.execute("""
        INSERT INTO customers (customer_id, company_name, contact_name) 
        VALUES (%s, %s, %s) 
        RETURNING *
    """, tuple(row))

# Не меняйте и не удаляйте эти строки - они нужны для проверки
conn.commit()
res_customers = cur.fetchall()

# Запустите цикл по списку employees_data и выполните запрос формата
# INSERT INTO table (column1, column2, ...) VALUES (%s, %s, ...) returning *", data)
# В конце каждого INSERT-запроса обязательно должен быть оператор returning *
# Используем enumerate, чтобы получить порядковый номер i (начиная с 1)
for i, row in enumerate(employees_data, start=1):
    if len(row) == 5:
        # В CSV 5 колонок: first_name, last_name, title, birth_date, notes
        # Вставляем сгенерированный i как employee_id
        cur.execute("""
            INSERT INTO employees (employee_id, first_name, last_name, title, birth_date, notes) 
            VALUES (%s, %s, %s, %s, %s, %s) 
            RETURNING *
        """, (i, row[0], row[1], row[2], row[3], row[4]))
    elif len(row) == 4:
        # Если 4 колонки (например, пустые notes вообще не читаются)
        cur.execute("""
            INSERT INTO employees (employee_id, first_name, last_name, title, birth_date) 
            VALUES (%s, %s, %s, %s, %s) 
            RETURNING *
        """, (i, row[0], row[1], row[2], row[3]))

# Не меняйте и не удаляйте эти строки - они нужны для проверки
conn.commit()
res_employees = cur.fetchall()


# Запустите цикл по списку orders_data и выполните запрос формата
# INSERT INTO table (column1, column2, ...) VALUES (%s, %s, ...) returning *", data)
# В конце каждого INSERT-запроса обязательно должен быть оператор returning *
for row in orders_data:
    cur.execute("""
        INSERT INTO orders (order_id, customer_id, employee_id, order_date, ship_city) 
        VALUES (%s, %s, %s, %s, %s) 
        RETURNING *
    """, tuple(row))


# Не меняйте и не удаляйте эти строки - они нужны для проверки
conn.commit()
res_orders = cur.fetchall()

# Закрытие курсора
cur.close()

# Закрытие соединения
conn.close()