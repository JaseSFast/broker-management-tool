import csv
from models import get_connection

CSV_PATH = "Broker_Groupings.csv"

def clean (value):
    """Trim spaces, convert empty / NBSP to None."""
    if value is None:
        return None
    v = str(value).replace("\xa0"," ").strip()
    return v if v !="" else None

def import_grouping():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM grouping_options")

    FIELD_MAP = {
        "CLUSTER_1": "cluster_1",
        "CLUSTER_2": "cluster_2",
        "CLUSTER_3": "cluster_3",
        "AR_CLUSTER": "ar",
        "STRATEGIC_GROUP": "strategic_group"
    }

    with open(CSV_PATH, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        count = 0
        for row in reader:
            for csv_col, field_name in FIELD_MAP.items():
                value = clean(row.get(csv_col))
                if not value:
                    continue

                cur.execute(
                    """
                    SELECT 1 FROM grouping_options
                    WHERE field_name = ? AND value = ?
                    """,
                    (field_name, value)
                )
                exist = cur.fetchone()
                if exist:
                    continue

                cur.execute(
                    """
                    INSERT INTO grouping_options (field_name, value, is_active, sort_order)
                    VALUES (?, ?, 1, NULL)
                    """,
                    (field_name, value),
                )
                count +=1
        
    conn.commit()
    conn.close()
    print(f"Imported or kept {count} unique option row from {CSV_PATH}")

if __name__ == "__main__":
    import_grouping()
