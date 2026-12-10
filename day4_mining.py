import hashlib
import time

def mine_block(index, data, previous_hash, difficulty=4):
    nonce = 0
    target = "0" * difficulty
    timestamp = time.time()
    start_time = time.time()

    while True:
        raw = f"{index}{timestamp}{data}{previous_hash}{nonce}"
        block_hash = hashlib.sha256(raw.encode()).hexdigest()
        if block_hash.startswith(target):
            elapsed = round(time.time() - start_time, 3)
            print(f"Block {index} mined in {elapsed}s | Nonce: {nonce}")
            print(f"Valid Hash: {block_hash}\n")
            return block_hash
        nonce += 1

h0 = mine_block(0, "Genesis Block", "0" * 64, difficulty=4)
h1 = mine_block(1, "Tx: UserA -> UserB (15 coins)", h0, difficulty=4)
h2 = mine_block(2, "Tx: UserB -> UserC (8 coins)", h1, difficulty=4)

