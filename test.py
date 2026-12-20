import tempfile
import unittest
from pathlib import Path

from blockchain import load_chain, mine_block, verify_chain
from hash import sha256
from merkle_tree import build_proof_artificial, merkle_tree, verify_proof_artificial


class AssignmentTests(unittest.TestCase):  
    def test_sha256_vectors(self) -> None:  
        self.assertEqual(  
            sha256(b""),  
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",  
        )  
        self.assertEqual(  
            sha256(b"abc"),  
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",  
        )  
        self.assertNotEqual(sha256(b"abc"), sha256(b"abd"))  

    def test_merkle_roots_and_proof(self) -> None:  
        self.assertEqual(  
            merkle_tree(["a", "b"]),  
            "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da",  
        )  
        self.assertEqual(  
            merkle_tree(["a", "b", "c"]),  
            "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38",  
        )  
        records = ["Alice -> Bob: 30", "Bob -> Carol: 10", "Carol -> Alice: 5"]  
        root = merkle_tree(records)  
        proof = build_proof_artificial(records, 1)  
        self.assertTrue(verify_proof_artificial(records[1], proof, root))  
        self.assertFalse(verify_proof_artificial("Bob -> Carol: 999", proof, root))  

    def test_mine_and_verify_tamper(self) -> None:  
        with tempfile.TemporaryDirectory() as tmp:  
            chain_path = str(Path(tmp) / "chain.json")  
            state = load_chain(chain_path, genesis_miner="Miner1")  
            state["pending_records"].extend(["Alice -> Bob: 30", "Bob -> Carol: 10"])  
            from blockchain import save_chain  

            save_chain(chain_path, state)  
            block = mine_block(chain_path, "Miner1")  
            self.assertTrue(block["hash"].startswith("00"))  
            self.assertTrue(block["records"][0].startswith("reward -> Miner1: 50"))  

            updated = load_chain(chain_path)  
            self.assertEqual(updated["pending_records"], [])  
            ok, msg = verify_chain(updated)  
            self.assertTrue(ok, msg)  

            updated["blocks"][1]["records"][1] = "Alice -> Bob: 9999"  
            ok_broken, msg_broken = verify_chain(updated)  
            self.assertFalse(ok_broken)  
            self.assertIn("Block 1", msg_broken)  


if __name__ == "__main__":  
    unittest.main()  