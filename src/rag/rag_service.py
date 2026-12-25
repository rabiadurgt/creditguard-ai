# src/rag/rag_service.py


from src.rag.embedder import Embedder
from src.rag.vector_store import FAISSStore
from src.rag.policy_loader import load_policies
from src.rag.chunker import chunk_documents
from src.rag.query_enhancer import QueryEnhancer
from src.rag.llm_reranker import LLMReranker
from src.rag.reasoning import PolicyReasoningEngine


class RAGService:
    def __init__(self):
        # 1. Core components
        self.embedder = Embedder()
        self.enhancer = QueryEnhancer()
        self.llm_reranker = LLMReranker()
        self.reasoning = PolicyReasoningEngine()

        # 2. Load policies and split them into chunks
        self.documents = load_policies()
        self.chunks = self._prepare_chunks(self.documents)

        # 3. Build the vector index once
        self.vector_store = self._build_index(self.chunks)

    def _prepare_chunks(self, documents):
        policy_chunks = chunk_documents(
            documents,
            chunk_size=300,
            overlap=50,
        )

        return [
            {
                "text": chunk["text"],
                "metadata": {
                    "source": chunk["source"]
                },
            }
            for chunk in policy_chunks
        ]

    def _build_index(self, chunks):
        if not chunks:
            return None

        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedder.embed_batch(texts)

        dim = len(embeddings[0])
        store = FAISSStore(dim)

        store.add(
            embeddings=embeddings,
            texts=texts,
            metadata=[chunk["metadata"] for chunk in chunks],
        )

        return store

    def retrieve(self, query: str, k: int = 3):
        if self.vector_store is None:
            return []

        # 1. Query enhancement
        expanded_query = self.enhancer.expand(query)

        # 2. Embed the expanded query
        query_embedding = self.embedder.embed(expanded_query)

        # 3. Retrieve candidate chunks
        results = self.vector_store.search(query_embedding, k=10)

        # 4. Rerank candidates
        reranked = self.llm_reranker.rank(query, results)
        top_k = reranked[:k]

        # 5. Explain retrieved results
        for doc in top_k:
            doc["reason"] = self.reasoning.explain(query, doc)

        return top_k

    def explain(self, query: str, k: int = 3):
        results = self.retrieve(query, k)

        return [
            {
                "policy": result["metadata"]["source"],
                "text": result["text"],
                "reason": result["reason"],
                "score": result.get("score", 0),
            }
            for result in results
        ]
