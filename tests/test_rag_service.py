
from unittest.mock import patch

import pytest

from src.rag.rag_service import RAGService


def test_prepare_chunks_splits_documents_and_preserves_source():
    engine = RAGService.__new__(RAGService)

    documents = [
        {
            "text": "abcdefghijkl",
            "source": "policy_credit",
        }
    ]

    chunks = engine._prepare_chunks(documents)

    assert len(chunks) == 1
    assert chunks[0]["text"] == "abcdefghijkl"
    assert chunks[0]["metadata"]["source"] == "policy_credit"


def test_prepare_chunks_preserves_source_across_multiple_chunks():
    engine = RAGService.__new__(RAGService)

    documents = [
        {
            "text": "A" * 650,
            "source": "policy_income",
        }
    ]

    chunks = engine._prepare_chunks(documents)

    assert len(chunks) == 3
    assert all(
        chunk["metadata"]["source"] == "policy_income"
        for chunk in chunks
    )
    assert all(
        len(chunk["text"]) <= 300
        for chunk in chunks
    )


def test_build_index_returns_none_for_empty_chunks():
    engine = RAGService.__new__(RAGService)

    result = engine._build_index([])

    assert result is None


def test_prepare_chunks_returns_empty_list_for_empty_documents():
    engine = RAGService.__new__(RAGService)

    chunks = engine._prepare_chunks([])

    assert chunks == []


def test_build_index_embeds_text_and_preserves_metadata():
    engine = RAGService.__new__(RAGService)

    engine.embedder = type(
        "FakeEmbedder",
        (),
        {
            "embed_batch": lambda self, texts: [
                [1.0, 0.0],
                [0.0, 1.0],
            ]
        },
    )()

    chunks = [
        {
            "text": "Income policy chunk",
            "metadata": {"source": "policy_income"},
        },
        {
            "text": "Credit policy chunk",
            "metadata": {"source": "policy_credit"},
        },
    ]

    store = engine._build_index(chunks)

    assert store.texts == [
        "Income policy chunk",
        "Credit policy chunk",
    ]
    assert store.metadata == [
        {"source": "policy_income"},
        {"source": "policy_credit"},
    ]
    assert store.index.ntotal == 2
