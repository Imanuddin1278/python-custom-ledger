import hashlib
import sqlite3
import sys
import time
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_FILE = "ledger.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS blocks (
            block_index INTEGER PRIMARY KEY,
            timestamp REAL,
            data TEXT,
            previous_hash TEXT,
            nonce INTEGER,
            hash TEXT
        )
    """)
    c.execute("SELECT COUNT(*) FROM blocks")
    if c.fetchone()[0] == 0:
        conn.commit()
        conn.close()
        mine_and_save("Genesis Block")
    else:
        conn.commit()
        conn.close()

def get_last_block():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM blocks ORDER BY block_index DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "index": row[0],
        "timestamp": row[1],
        "data": row[2],
        "previous_hash": row[3],
        "nonce": row[4],
        "hash": row[5]
    }

def mine_and_save(data):
    last_block = get_last_block()
    prev_hash = last_block["hash"] if last_block else "0" * 64
    index = (last_block["index"] + 1) if last_block else 0
    timestamp = time.time()
    nonce = 0

    while True:
        raw = f"{index}{timestamp}{data}{prev_hash}{nonce}"
        h = hashlib.sha256(raw.encode()).hexdigest()
        if h.startswith("000"):
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            c.execute(
                "INSERT INTO blocks VALUES (?, ?, ?, ?, ?, ?)",
                (index, timestamp, data, prev_hash, nonce, h)
            )
            conn.commit()
            conn.close()
            return {
                "index": index,
                "timestamp": timestamp,
                "data": data,
                "previous_hash": prev_hash,
                "nonce": nonce,
                "hash": h
            }
        nonce += 1

def fetch_all_blocks():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM blocks ORDER BY block_index ASC")
    rows = c.fetchall()
    conn.close()
    return [
        {
            "index": r[0],
            "timestamp": r[1],
            "data": r[2],
            "previous_hash": r[3],
            "nonce": r[4],
            "hash": r[5]
        }
        for r in rows
    ]

@app.route("/chain", methods=["GET"])
def get_chain():
    chain = fetch_all_blocks()
    return jsonify({"length": len(chain), "chain": chain})

@app.route("/mine", methods=["POST"])
def mine():
    body = request.get_json(silent=True) or {}
    tx = body.get("data", "Empty Tx")
    return jsonify(mine_and_save(tx)), 201

@app.route("/validate", methods=["GET"])
def validate_chain():
    chain = fetch_all_blocks()
    for i in range(1, len(chain)):
        curr = chain[i]
        prev = chain[i - 1]
        raw = f"{curr['index']}{curr['timestamp']}{curr['data']}{curr['previous_hash']}{curr['nonce']}"
        recalc_hash = hashlib.sha256(raw.encode()).hexdigest()
        if curr["hash"] != recalc_hash or curr["previous_hash"] != prev["hash"]:
            return jsonify({"valid": False, "corrupted_block": curr["index"]}), 400
    return jsonify({"valid": True, "total_blocks": len(chain)})

if __name__ == "__main__":
    init_db()
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    app.run(host="0.0.0.0", port=port)
