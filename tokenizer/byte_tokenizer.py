"""Tokenizer byte UTF-8 à vocabulaire fixe de 256 tokens."""
class ByteTokenizer:
    vocab_size = 256
    def encode(self, text: str) -> list[int]:
        return list(text.encode("utf-8"))
    def decode(self, tokens) -> str:
        data = bytes(int(t) % 256 for t in tokens)
        return data.decode("utf-8", errors="replace")
