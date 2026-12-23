from __future__ import annotations

import re
import unicodedata

WORD_PATTERN = re.compile(r"[^\W_]+(?:['’][^\W_]+)?", re.UNICODE)

class Tokenizer:

    def normalize(self, source_text: str) -> str:
        normalized_text = unicodedata.normalize("NFKC", source_text)
        return normalized_text.casefold()

    def tokenize(self, source_text: str) -> list[str]:
        normalized_text = self.normalize(source_text)
        return [
            match.group(0)
            for match in WORD_PATTERN.finditer(normalized_text)
        ]
