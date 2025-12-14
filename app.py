from flask import Flask, render_template, request, redirect, url_for
from models import get_connection

import random

def generate_unique_primary_id(conn):
    """Generate a unique 8-digit Primary ID not currently used by any broker."""
    cur = conn.cursor()
    while True:
        new_id = str(random.randit(10_000_000, 99_999_999))
        cur.execute("SELECT 1 FROM brokers WHERE primary_id = ?", (new_id))
        row = cur.fetchone()
        if row is None:
            return new_id

app = Flask(__name__)

@app.route("/", methods=["GET"])
def brokers():
    query = request.args.get("q","").strip().lower()

    conn = get_connection()
    cur = conn.cursor()

    brokers = []
    cluster1_summary = []

    if query:
        cur.execute(
            """
            SELECT account_id, account_name, primary_id,
                    cluster_1, cluster_2, cluster_3,
                     ar, strategic_group
            FROM brokers
             WHERE LOWER (account_id) LIKE ?
              OR LOWER(account_name) LIKE ?
            ORDER BY account_name
            """,
            (f"%{query}%", f"%{query}%")
        )

        rows = cur.fetchall()

        for r in rows:
            brokers.append({
                "account_id": r[0],
                "account_name": r[1],
                "primary_id": r[2],
                "cluster_1": r[3],
                "cluster_2": r[4],
                "cluster_3": r[5],
                "ar": r[6],
                "strategic_group": r[7],
            })

    else:
        cur.execute(
            """
            SELECT COALESCE(NULLIF(cluster_1, ''), 'Unassigned') AS cluster_1,
                COUNT(*) AS broker_count
            FROM brokers
            GROUP BY COALESCE(NULLIF(cluster_1, ''), 'Unassigned')
            ORDER BY broker_count DESC, cluster_1
            """
        )
        
        rows = cur.fetchall()
        for r in rows:
            cluster1_summary.append({
                "cluster_1": r[0],
                "broker_count": r[1],
            })

    conn.close()

    return render_template(
        "brokers.html",
        query=query,
        brokers=brokers,
        cluster1_summary=cluster1_summary,
    )



@app.route("/bulk-edit", methods=["POST"])
def bulk_edit():
    selected_ids = request.form.getlist("selected_ids")
    print(">>> HIT /bulk-edit, selected_ids =", selected_ids)

    if not selected_ids:
        return "No brokers were seleted.", 400
    
    conn = get_connection()
    cur = conn.cursor()

    placeholders = ",".join("?" for _ in selected_ids)
    cur.execute(
        f"""
        SELECT account_id, account_name, primary_id,
                    cluster_1, cluster_2, cluster_3,
                    ar, strategic_group
        FROM brokers
        WHERE account_id IN ({placeholders})
        ORDER BY account_name
        """,
        selected_ids
    )
    rows = cur.fetchall()

    brokers = []
    for r in rows:
        brokers.append({
            "account_id": r[0],
            "account_name": r[1],
            "primary_id": r[2],
            "cluster_1": r[3],
            "cluster_2": r[4],
            "cluster_3": r[5],
            "ar": r[6],
            "strategic_group": r[7],
        })

    has_existing_primary = any(b["primary_id"] for b in brokers)

    def get_options(field_name):
        cur.execute(
            """
            SELECT value
            FROM grouping_options
            WHERE field_name = ?
                AND is_active = 1
            ORDER BY sort_order, value
            """,
            (field_name,)
        )
        return [row[0] for row in cur.fetchall()]
    
    cluster1_options = get_options("cluster_1")
    cluster2_options = get_options("cluster_2")
    cluster3_options = get_options("cluster_3")
    ar_options = get_options("ar")
    strategic_options = get_options("strategic_group")

    conn.close

    return render_template(
        "bulk_edit.html",
        brokers=brokers,
        has_existing_primary=has_existing_primary,
        cluster1_options=cluster1_options,
        cluster2_options=cluster2_options,
        cluster3_options=cluster3_options,
        ar_options=ar_options,
        strategic_options=strategic_options,

        )

@app.route("/bulk-edit/apply", methods=["POST"])
def bulk_edit_apply():
    selected_ids = request.form.getlist("selected_ids")
    if not selected_ids:
        return "No brokers selected.", 400
    
    cluster_1 = request.form.get("cluster_1") or None
    cluster_2 = request.form.get("cluster_2") or None
    cluster_3 = request.form.get("cluster_3") or None
    ar = request.form.get("ar") or None
    strategic_group = request.form.get("strategic_group") or None

    conn = get_connection()
    cur = conn.cursor()

    new_primary_id = generate_unique_primary_id(conn)
    print(">>>Bulk edit new_primary_id", new_primary_id)

    for acc_id in selected_ids:
        cur.execute(
            """
            UPDATE brokers
            SET primary_id = ?,
                cluster_1 = COALESCE(?, cluster_1),
                cluster_2 = COALESCE(?, cluster_2),
                cluster_3 = COALESCE(?, cluster_3),
                ar = COALESCE(?, ar),
                strategic_group = COALESCE(?, strategic_group),
            WHERE account_id = ?
            """,
            (
                new_primary_id,
                cluster_1,
                cluster_2,
                cluster_3,
                ar,
                strategic_group,
                acc_id,
            )
        )
    
    conn.commit()
    conn.close

    return redirect(url_for("brokers"))

if __name__ == "__main__":
    app.run(debug=True)