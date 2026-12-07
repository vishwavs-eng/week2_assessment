import psycopg2

def get_orders(customer_id):
    conn = psycopg2.connect(
        host="localhost",
        database="week_assessment",
        user="postgres",
        password="postgres",
        port="5432"
    )
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE customer_id = %s", (customer_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

print("Normal:", get_orders(1))

try:
    print("Injection:", get_orders("1 OR 1=1"))
except Exception as e:
    print("Injection Blocked:", e)