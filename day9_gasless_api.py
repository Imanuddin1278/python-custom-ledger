import hashlib
import json
import os
import sqlite3
import sys
import time
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_FILE = "ledger_gasless.db"
GAS_FEE = 0.0  # Zero gas fee for Fiverr client integrations
API_KEY = os.environ.get("LEDGER_API_KEY", "sk_live_change_this_in_production")

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-API-Key"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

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
        mine_and_save({
            "event_type": "GENESIS",
            "reference_id": "BLOCK_0",
            "payload": {"message": "Gasless Audit Ledger Initialized"},
            "gas_fee": GAS_FEE
        })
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
        "data": json.loads(row[2]),
        "previous_hash": row[3],
        "nonce": row[4],
        "hash": row[5]
    }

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
            "data": json.loads(r[2]),
            "previous_hash": r[3],
            "nonce": r[4],
            "hash": r[5]
        }
        for r in rows
    ]

def mine_and_save(record_dict):
    last_block = get_last_block()
    prev_hash = last_block["hash"] if last_block else "0" * 64
    index = (last_block["index"] + 1) if last_block else 0
    timestamp = time.time()
    nonce = 0
    data_str = json.dumps(record_dict, sort_keys=True)

    while True:
        raw = f"{index}{timestamp}{data_str}{prev_hash}{nonce}"
        h = hashlib.sha256(raw.encode()).hexdigest()
        if h.startswith("000"):
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            c.execute(
                "INSERT INTO blocks VALUES (?, ?, ?, ?, ?, ?)",
                (index, timestamp, data_str, prev_hash, nonce, h)
            )
            conn.commit()
            conn.close()
            return {
                "index": index,
                "timestamp": timestamp,
                "data": record_dict,
                "previous_hash": prev_hash,
                "nonce": nonce,
                "hash": h
            }
        nonce += 1

init_db()

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "Zero-Gas Plug-and-Play Immutable Ledger API",
        "gas_fee": GAS_FEE,
        "status": "ready",
        "endpoints": ["POST /record", "GET /verify/<reference_id>", "GET /chain", "GET /validate"]
    })

@app.route("/record", methods=["POST"])
def record_event():
    client_key = request.headers.get("X-API-Key")
    if client_key != API_KEY:
        return jsonify({"error": "Unauthorized: Invalid or missing X-API-Key"}), 401

    body = request.get_json(silent=True) or {}
    event_type = body.get("event_type", "TRANSACTION")
    reference_id = body.get("reference_id")
    payload = body.get("payload", {})

    if not reference_id:
        return jsonify({"error": "Missing required field: reference_id"}), 400

    record_data = {
        "event_type": event_type,
        "reference_id": str(reference_id),
        "payload": payload,
        "gas_fee": GAS_FEE
    }
    block = mine_and_save(record_data)
    return jsonify({
        "status": "recorded",
        "gas_fee_charged": GAS_FEE,
        "block_index": block["index"],
        "block_hash": block["hash"]
    }), 201

@app.route("/verify/<reference_id>", methods=["GET"])
def verify_reference(reference_id):
    for block in fetch_all_blocks():
        if block["data"].get("reference_id") == str(reference_id):
            return jsonify({
                "verified": True,
                "reference_id": reference_id,
                "block_index": block["index"],
                "block_hash": block["hash"],
                "timestamp": block["timestamp"],
                "data": block["data"]
            })
    return jsonify({"verified": False, "reference_id": reference_id}), 404

@app.route("/chain", methods=["GET"])
def get_chain():
    chain = fetch_all_blocks()
    return jsonify({"length": len(chain), "chain": chain})

@app.route("/validate", methods=["GET"])
def validate_chain():
    chain = fetch_all_blocks()
    for i in range(1, len(chain)):
        curr = chain[i]
        prev = chain[i - 1]
        data_str = json.dumps(curr["data"], sort_keys=True)
        raw = f"{curr['index']}{curr['timestamp']}{data_str}{curr['previous_hash']}{curr['nonce']}"
        recalc_hash = hashlib.sha256(raw.encode()).hexdigest()
        if curr["hash"] != recalc_hash or curr["previous_hash"] != prev["hash"]:
            return jsonify({"valid": False, "corrupted_block": curr["index"]}), 400
    return jsonify({"valid": True, "total_blocks": len(chain)})

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    app.run(host="0.0.0.0", port=port)
