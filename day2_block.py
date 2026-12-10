import hashlib
import time

def create_block(index, data, previous_hash):
    timestamp = time.time()
    raw_text = f"{index}{timestamp}{data}{previous_hash}"
    block_hash = hashlib.sha256(raw_text.encode()).hexdigest()
    return {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "previous_hash": previous_hash,
        "hash": block_hash
    }

genesis_block = create_block(0, "Genesis Block - First Entry", "0" * 64)

print("Block Index:", genesis_block["index"])
print("Data:", genesis_block["data"])
print("Previous Hash:", genesis_block["previous_hash"])
print("Block Hash:", genesis_block["hash"])
print("Hash Length:", len(genesis_block["hash"]), "characters")

