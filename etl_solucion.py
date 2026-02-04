# ./etl.py
import os
import csv
from datetime import datetime
from typing import List, Dict, Any

import psycopg2


# Configuración: variables de entorno con defaults iguales a los originales
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "etl_workshop")
DB_USER = os.getenv("DB_USER", "etl_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "etl_password")
DB_PORT = int(os.getenv("DB_PORT", "5432"))

CSV_PATH = os.getenv("CSV_PATH", "data/raw/customers.csv")


def get_db_connection():
    """
    Crea una conexión nueva. Mantiene autocommit=True para preservar la semántica
    original (cada operación se confirma de inmediato).
    """
    conn = psycopg2.connect(
        host=DB_HOST,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT,
    )
    conn.autocommit = True
    return conn


def extract(csv_path: str = CSV_PATH) -> List[Dict[str, Any]]:
    """
    Lee el CSV y devuelve una lista de dicts. Conserva el mismo encoding y manejo
    básico que el original.
    """
    with open(csv_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_raw(conn, rows: List[Dict[str, Any]]) -> None:
    """
    Inserta en raw_customers usando consultas parametrizadas. Mantiene el manejo
    de excepciones silencioso (pass) para no cambiar el comportamiento observable.
    """
    insert_sql = """
        INSERT INTO raw_customers
        (id, first_name, last_name, email, birth_date, country, signup_date, amount_spent)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    with conn.cursor() as cur:
        for row in rows:
            try:
                cur.execute(
                    insert_sql,
                    (
                        row.get("id"),
                        row.get("first_name"),
                        row.get("last_name"),
                        row.get("email"),
                        row.get("birth_date"),
                        row.get("country"),
                        row.get("signup_date"),
                        row.get("amount_spent"),
                    ),
                )
            except Exception:
                # Se mantiene el silencio de errores para no cambiar resultados visibles
                pass


def _parse_birth_date(value: Any):
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except Exception:
        return datetime(1900, 1, 1).date()


def _parse_signup_datetime(value: Any):
    try:
        return datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S")
    except Exception:
        return datetime.now()


def _parse_amount(value: Any) -> float:
    try:
        return float(str(value))
    except Exception:
        return 0.0


def transform_and_load(conn) -> None:
    """
    Lee de raw_customers las columnas explícitas, transforma y carga en customers.
    Mantiene defaults y manejo silencioso de errores para no alterar el comportamiento.
    """
    select_sql = """
        SELECT
            id, first_name, last_name, email, birth_date, country, signup_date, amount_spent
        FROM raw_customers
    """
    insert_sql = """
        INSERT INTO customers
        (customer_id, full_name, email, birth_date, country, signup_date, amount_spent)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    with conn.cursor() as cur:
        cur.execute(select_sql)
        rows = cur.fetchall()

        for (
            rid,
            first_name,
            last_name,
            email,
            birth_date,
            country,
            signup_date,
            amount_spent,
        ) in rows:

            full_name = (str(first_name) + " " + str(last_name)).upper()
            bd = _parse_birth_date(birth_date)
            sd = _parse_signup_datetime(signup_date)
            amount = _parse_amount(amount_spent)

            try:
                cur.execute(
                    insert_sql,
                    (rid, full_name, email, bd, country, sd, amount),
                )
            except Exception:
                # Se mantiene el silencio de errores para no cambiar resultados visibles
                pass


def main():
    rows = extract(CSV_PATH)
    with get_db_connection() as conn:
        load_raw(conn, rows)
        transform_and_load(conn)


if __name__ == "__main__":
    main()
