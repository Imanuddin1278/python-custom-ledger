import hashlib, time, sys
from flask import Flask, jsonify, request

app = Flask(__name__)
chain = []

def add_block(data):
    prev_hash = chain[-1]["hash"] if chain else "0" * 64
    index = len(chain)
    timestamp = time.time()
    nonce = 0
    while True:
        raw = f"{index}{timestamp}{data}{prev_hash}{nonce}"
        h = hashlib.sha256(raw.encode()).hexdigest()
        if h.startswith("000"):
            block = {
                "index": index,
                "timestamp": timestamp,
                "data": data,
                "previous_hash": prev_hash,
                "nonce": nonce,
                "hash": h
            }
            chain.append(block)
            return block
        nonce += 1

add_block("Genesis Block")

@app.route("/chain", methods=["GET"])
def get_chain():
    return jsonify({"length": len(chain), "chain": chain})

@app.route("/mine", methods=["POST"])
def mine():
    tx = request.json.get("data", "Empty Tx")
    return jsonify(add_block(tx)), 201

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    app.run(host="0.0.0.0", port=port)

