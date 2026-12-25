from typing import Dict, List


def chunk_documents(
    documents: List[Dict[str, str]],
    chunk_size: int = 300,
    overlap: int = 50,
) -> List[Dict[str, str]]:
    """
    Split policy documents into overlapping text chunks.

    Each input document must contain:
        - text: The policy document content.
        - source: The policy document source name.

    Each output chunk preserves both the text and source.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be greater than or equal to 0 "
            "and smaller than chunk_size"
        )

    chunks = []
    step = chunk_size - overlap

    for document in documents:
        text = document["text"]
        source = document["source"]

        start = 0

        while start < len(text):
            end = start + chunk_size

            chunks.append({
                "text": text[start:end],
                "source": source,
            })

            start += step

    return chunks
