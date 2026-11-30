import unittest
from tokenizer.byte_tokenizer import ByteTokenizer
class TestTokenizer(unittest.TestCase):
    def test_roundtrip(self):
        t=ByteTokenizer(); s="Nova IA — bonjour 🌟"
        self.assertEqual(t.decode(t.encode(s)),s)
    def test_vocab(self):
        self.assertEqual(ByteTokenizer.vocab_size,256)
if __name__=="__main__": unittest.main()
