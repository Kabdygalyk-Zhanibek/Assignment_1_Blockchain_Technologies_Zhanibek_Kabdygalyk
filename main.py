# Начальные значения хэша (первые 32 бита дробных частей квадратных корней первых 8 простых чисел)
import time

H_INIT = [
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
    0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
]

# 64 раундовые константы (первые 32 бита дробных частей кубических корней первых 64 простых чисел)
K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
]


def _rotr(x: int, n: int) -> int:
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def sha256(data: bytes) -> str:
    bit_len = len(data) * 8
    msg = bytearray(data)
    msg.append(0x80)

    while (len(msg) % 64) != 56:
        msg.append(0x00)

    # Добавляем исходную длину сообщения в битах (8 байт, big-endian)
    msg.extend(bit_len.to_bytes(8, "big"))

    h = list(H_INIT)

    for offset in range(0, len(msg), 64):
        block = msg[offset:offset + 64]
        w = [int.from_bytes(block[i:i + 4], "big") for i in range(0, 64, 4)]

        for i in range(16, 64):
            s0 = _rotr(w[i - 15], 7) ^ _rotr(w[i - 15], 18) ^ (w[i - 15] >> 3)
            s1 = _rotr(w[i - 2], 17) ^ _rotr(w[i - 2], 19) ^ (w[i - 2] >> 10)
            w.append((w[i - 16] + s0 + w[i - 7] + s1) & 0xFFFFFFFF)

        a, b, c, d, e, f, g, h_val = h

        for i in range(64):
            S1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
            ch = (e & f) ^ ((~e) & g)
            temp1 = (h_val + S1 + ch + K[i] + w[i]) & 0xFFFFFFFF
            S0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
            maj = (a & b) ^ (a & c) ^ (b & c)
            temp2 = (S0 + maj) & 0xFFFFFFFF

            h_val = g
            g = f
            f = e
            e = (d + temp1) & 0xFFFFFFFF
            d = c
            c = b
            b = a
            a = (temp1 + temp2) & 0xFFFFFFFF

        # Прибавляем результат блока к текущему состоянию
        h = [(x + y) & 0xFFFFFFFF for x, y in zip(h, [a, b, c, d, e, f, g, h_val])]

    return "".join(f"{val:08x}" for val in h)

class merkle_tree:
    def __init__(self) -> None:
        self.just

    def merkle_tree(data: list[str]) -> str:
        if not data:
            return sha256(b"")
        hashes = [sha256(x.encode("utf-8")) for x in data]

        while len(hashes) > 1:
            if len(hashes) % 2 == 1:
                hashes.append(hashes[-1])
            save = []
            for i in range(0, len(hashes), 2):
                pair = hashes[i] + hashes[i + 1]
                save.append(sha256(pair.encode("utf-8")))
            hashes = save

        return hashes[0]

    def build_proof_artificial(records: list[str], index: int) -> list[tuple[str, str]]:
        if index < 0 or index >= len(records):
            raise IndexError("Record index out of range")
        level = [sha256(r.encode("utf-8")) for r in records]
        proof: list[tuple[str, str]] = []
        idx = index
        while len(level) > 1:
            if len(level) % 2 == 1:
                level.append(level[-1])
            if idx % 2 == 0:
                proof.append((level[idx + 1], "right"))
            else:
                proof.append((level[idx - 1], "left"))
            level = [sha256((level[i] + level[i + 1]).encode("utf-8")) for i in range(0, len(level), 2)]
            idx //= 2
        return proof

    def verify_proof_artificial(record: str, proof: list[tuple[str, str]], root: str) -> bool:
        cur = sha256(record.encode("utf-8"))
        for sibling_hash, side in proof:
            pair = (sibling_hash + cur) if side == "left" else (cur + sibling_hash)
            cur = sha256(pair.encode("utf-8"))
        return cur == root.lower()

class Block:
    def __init__(self, index, data, pre_hash) -> None:
        self.index = index
        self.data = data
        self.pre_hash = pre_hash
        self.timestamp = time.time()
        self.hash = self.block_hash()

    def block_hash(self) -> int:
        return sha256(f"{self.index}{self.data}{self.pre_hash}{self.timestamp}".encode("utf-8"))



if __name__ == "__main__":
    array = ["A", "B"]
    merkle_tree.build_proof_artificial(array, 0)
    print(sha256(bytes((sha256(b"A") + sha256(b"B")), "utf-8")))
    hash = ""
    for x in range(80):
        hash += "0"
    hash0 = sha256(bytes(hash, "utf-8"))
    first = Block(0, "A", hash0)
    second = Block(1, "B", first.hash)
    print(first.index, first.data, first.pre_hash, first.timestamp, first.hash)
    print(second.index, second.data, second.pre_hash, second.timestamp, second.hash)

