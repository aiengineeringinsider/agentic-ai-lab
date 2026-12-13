"""chapter_03/tokens.py: token counting and cost estimation for one model call."""

from __future__ import annotations

import tiktoken

ENC = tiktoken.get_encoding("o200k_base")  # one model family's tokeniser


def count_tokens(text: str) -> int:
    return len(ENC.encode(text))


def estimate_cost(prompt: str, expected_output_tokens: int,
                  usd_per_m_input: float, usd_per_m_output: float) -> float:
    """Output tokens are usually priced several times higher than input."""
    input_tokens = count_tokens(prompt)
    return (input_tokens * usd_per_m_input
            + expected_output_tokens * usd_per_m_output) / 1_000_000


if __name__ == "__main__":
    for sample in ["The refund was approved.",
                   "Le remboursement a ete approuve.",
                   '{"order_id": "ORD-20271104-88213", "status": "approved"}']:
        print(f"{count_tokens(sample):>3} tokens  {sample}")
