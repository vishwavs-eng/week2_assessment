import psycopg2

conn = psycopg2.connect(
    dbname="week_assessment",
    user="postgres",
    password="postgres",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

def get_orders(customer_id):
    try:
        cur.execute("SELECT * FROM big_orders WHERE customer_id = %s", (customer_id,))
        return cur.fetchall()
    except Exception as e:
        print("Blocked:", e)
        conn.rollback()
        return []

print("Normal 50 ->", len(get_orders(50)), "rows")
print("Injection '1 OR 1=1' ->", len(get_orders("1 OR 1=1")), "rows")

cur.close()
conn.close()