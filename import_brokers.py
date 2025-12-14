import csv
from models import get_connection

CSV_PATH = "Broker_Listing.csv"

def clean(value: str | None) -> str | None:
    """Trim spaces, covert empty / NBSP to None."""
    if value is None:
        return None
    v = str(value).replace("\xa0"," ").strip()
    return v if v !="" else None

def import_brokers():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM brokers")

    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        count = 0
        for row in reader:
            account_id = clean(row.get("ACCOUNT_ID"))
            account_name = clean(row.get("ACCOUNT_NAME"))
            primary_id = clean(row.get("PRIMARY_ID"))
            cluster_1 = clean(row.get("CLUSTER_1"))
            cluster_2 = clean(row.get("CLUSTER_2"))
            cluster_3 = clean(row.get("CLUSTER_3"))
            ar = clean(row.get("AR"))
            strategic_group = clean(row.get("STRATEGIC_GROUP"))

            if not account_id and not account_name:
                continue

            cur.execute(
                """
                INSERT INTO brokers (
                    account_id,
                    account_name,
                    primary_id,
                    cluster_1,
                    cluster_2,
                    cluster_3,
                    ar,
                    strategic_group
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    account_id,
                    account_name,
                    primary_id,
                    cluster_1,
                    cluster_2,
                    cluster_3,
                    ar,
                    strategic_group
                ),
            )
            count += 1

    conn.commit()
    conn.close()
    print(f"Imported {count} broker rows from {CSV_PATH}")


if __name__ == "__main__":
    import_brokers()