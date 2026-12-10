import hashlib
import time

class Block:
    def __init__(self, index, data, previous_hash):
        self.index = index
        self.timestamp = time.time()
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        raw = f"{self.index}{self.timestamp}{self.data}{self.previous_hash}"
        return hashlib.sha256(raw.encode()).hexdigest()

def is_chain_valid(chain):
    for i in range(1, len(chain)):
        current = chain[i]
        previous = chain[i - 1]
        if current.hash != current.calculate_hash():
            print(f"INVALID: Block {current.index} data was tampered!")
            return False
        if current.previous_hash != previous.hash:
            print(f"INVALID: Block {current.index} link is broken!")
            return False
    return True

# Build the ledger
ledger = [Block(0, "Genesis Block", "0" * 64)]
ledger.append(Block(1, "Andi pays Budi 50 coins", ledger[-1].hash))
ledger.append(Block(2, "Budi pays Citra 20 coins", ledger[-1].hash))

print("Chain valid before tampering?", is_chain_valid(ledger))

# Simulate a bad block (tampering with Block 1)
ledger[1].data = "Andi pays Budi 5000 coins"
print("Chain valid after tampering?", is_chain_valid(ledger))

