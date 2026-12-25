from src.rag.chunker import chunk_documents


def test_chunk_documents_preserves_source():
    documents = [
        {
            "text": "abcdefghijkl",
            "source": "policy_credit",
        }
    ]

    chunks = chunk_documents(
        documents,
        chunk_size=10,
        overlap=2,
    )

    assert len(chunks) == 2
    assert chunks[0] == {
        "text": "abcdefghij",
        "source": "policy_credit",
    }
    assert chunks[1] == {
        "text": "ijkl",
        "source": "policy_credit",
    }


def test_chunk_documents_returns_empty_list_for_empty_input():
    chunks = chunk_documents([])

    assert chunks == []


def test_chunk_documents_skips_empty_document_text():
    documents = [
        {
            "text": "",
            "source": "policy_empty",
        }
    ]

    chunks = chunk_documents(documents)

    assert chunks == []
