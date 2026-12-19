import psycopg2

## Bu değeri localinde çalışırken kendi passwordün yap. Ama kodu pushlarken 'postgres' olarak bırak.
password = 'postgres'

## Tabloları ayrı bir schema'ya kurduysan (README → "İpucu: Ayrı Schema Kullanmak") burayı o schema'nın adı yap.
## Pushlarken değiştirmene gerek yok.
schema = 'public'

def connect_db():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="postgres",
        user="postgres",
        password=password,
        options=f"-c search_path={schema},public"
    )

# 1- Null emailleri 'unknown@example.com' ile değiştir
def clean_null_emails():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""UPDATE customers
SET email = 'unknown@example.com'
WHERE email IS NULL;""")
            conn.commit()

# 2- Hatalı emailleri bul
def find_invalid_emails():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT *
FROM customers
WHERE email NOT LIKE '%@%';""")
            return cur.fetchall()

# 3- İsimlerin ilk 3 harfi
def get_first_3_letters_of_names():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    full_name,
    LEFT(full_name, 3) AS short_name
FROM customers;""")
            return cur.fetchall()

# 4- Email domainlerini bul
def get_email_domains():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    full_name,
    SPLIT_PART(email, '@', 2) AS domain
FROM customers;""")
            return cur.fetchall()

# 5- İsim ve email birleştir
def concat_name_and_email():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    CONCAT(full_name, ' - ', email) AS full_info
FROM customers;""")
            return cur.fetchall()

# 6- Sipariş tutarlarını tam sayıya çevir
def cast_total_amount_to_integer():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    order_id,
    CAST(total_amount AS INTEGER) AS total_amount
FROM orders;""")
            return cur.fetchall()

# 7- Email '@' pozisyonu
def find_at_position_in_email():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    full_name,
    POSITION('@' IN email) AS at_position
FROM customers;""")
            return cur.fetchall()

# 8- NULL kategoriyi 'Unknown' olarak göster (COALESCE, tabloyu değiştirme)
def fill_null_product_category():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    product_name,
    COALESCE(category, 'Unknown') AS product_category
FROM products;""")
            return cur.fetchall()

# 9- Siparişleri tutara göre sırala (RANK)
def rank_customers_by_spending():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    customer_id,
    total_amount,
    RANK() OVER (ORDER BY total_amount DESC) AS rank_by_spend
FROM orders;""")
            return cur.fetchall()

# 10- Siparişlerde running total (order_id sırasıyla, tüm siparişler boyunca)
def running_total_per_customer():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    order_id,
    customer_id,
    total_amount,
    SUM(total_amount) OVER (ORDER BY order_id) AS running_total
FROM orders
ORDER BY order_id;""")
            return cur.fetchall()

# 11- Elektronik ve Beyaz Eşya ürünleri (UNION)
def get_electronics_and_appliances():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT product_name, category
FROM products
WHERE category = 'Electronics'

UNION

SELECT product_name, category
FROM products
WHERE category = 'Appliances';""")
            return cur.fetchall()

# 12- Tüm siparişler + siparişi olmayan müşteriler (LEFT JOIN veya UNION ALL)
def get_orders_with_missing_customers():
    with connect_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT
    customer_id,
    total_amount
FROM orders

UNION ALL

SELECT
    c.customer_id,
    CAST(NULL AS NUMERIC(10,2)) AS total_amount
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
);""")
            return cur.fetchall()