"""
Vector Store — ChromaDB based knowledge base with search
Uses paraphrase-multilingual-MiniLM-L12-v2 for EN+AR bilingual embedding.
"""

import os
from typing import List, Dict, Any, Optional
from pathlib import Path
from loguru import logger

_collection = None
_property_collection = None
_embedding_fn = None


def _get_embedding_function():
    """Get multilingual SentenceTransformer embedding function for ChromaDB."""
    global _embedding_fn
    if _embedding_fn is not None:
        return _embedding_fn
    try:
        from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
        model_name = os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
        _embedding_fn = SentenceTransformerEmbeddingFunction(model_name=model_name)
        logger.info(f"✅ Multilingual embedding model loaded: {model_name}")
        return _embedding_fn
    except Exception as e:
        logger.warning(f"⚠️ Could not load multilingual embeddings: {e}. Using ChromaDB defaults.")
        return None


def _get_chroma_client():
    """Get the shared ChromaDB PersistentClient"""
    try:
        import chromadb
        from chromadb.config import Settings
        persist_dir = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_data")
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        return chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False),
        )
    except Exception as e:
        logger.error(f"ChromaDB client init failed: {e}")
        return None


def get_chroma_collection():
    """Get or create the QA knowledge base collection"""
    global _collection
    if _collection is not None:
        return _collection

    client = _get_chroma_client()
    if client is None:
        return None

    try:
        ef = _get_embedding_function()
        kwargs = {"name": "real_estate_kb", "metadata": {"hnsw:space": "cosine"}}
        if ef:
            kwargs["embedding_function"] = ef
        try:
            _collection = client.get_or_create_collection(**kwargs)
        except Exception as conflict_err:
            if "Embedding function conflict" in str(conflict_err) or "embedding function already exists" in str(conflict_err).lower():
                logger.warning("⚠️ KB collection has stale embeddings — recreating...")
                try:
                    client.delete_collection("real_estate_kb")
                except Exception:
                    pass
                _collection = client.get_or_create_collection(**kwargs)
            else:
                raise
        logger.info(f"✅ ChromaDB KB collection ready ({_collection.count()} docs)")
        return _collection
    except Exception as e:
        logger.error(f"ChromaDB KB collection init failed: {e}")
        return None


def get_property_collection():
    """Get or create the property profiles collection for semantic matching"""
    global _property_collection
    if _property_collection is not None:
        return _property_collection

    client = _get_chroma_client()
    if client is None:
        return None

    try:
        ef = _get_embedding_function()
        kwargs = {"name": "property_profiles", "metadata": {"hnsw:space": "cosine"}}
        if ef:
            kwargs["embedding_function"] = ef
        try:
            _property_collection = client.get_or_create_collection(**kwargs)
        except Exception as conflict_err:
            if "Embedding function conflict" in str(conflict_err) or "embedding function already exists" in str(conflict_err).lower():
                logger.warning("⚠️ Property profiles collection has stale embeddings — recreating...")
                try:
                    client.delete_collection("property_profiles")
                except Exception:
                    pass
                _property_collection = client.get_or_create_collection(**kwargs)
            else:
                raise
        logger.info(f"✅ ChromaDB property profiles collection ready ({_property_collection.count()} docs)")
        return _property_collection
    except Exception as e:
        logger.error(f"ChromaDB property profiles collection init failed: {e}")
        return None


def add_documents(texts: List[str], metadatas: Optional[List[dict]] = None, ids: Optional[List[str]] = None):
    """Add documents to the vector store"""
    collection = get_chroma_collection()
    if collection is None:
        return

    if ids is None:
        import uuid
        ids = [str(uuid.uuid4()) for _ in texts]

    if metadatas is None:
        metadatas = [{"source": "kb"} for _ in texts]

    collection.add(documents=texts, metadatas=metadatas, ids=ids)
    logger.info(f"📚 Added {len(texts)} documents to KB")


def search_knowledge(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """Search knowledge base for relevant content"""
    collection = get_chroma_collection()
    if collection is None or collection.count() == 0:
        return []

    try:
        results = collection.query(
            query_texts=[query],
            n_results=min(top_k, collection.count()),
        )

        output = []
        for i, doc in enumerate(results["documents"][0]):
            distance = results["distances"][0][i] if results.get("distances") else 0
            score = 1 - distance  # cosine distance to similarity
            output.append({
                "content": doc,
                "score": round(score, 3),
                "metadata": results["metadatas"][0][i] if results.get("metadatas") else {},
            })

        return output

    except Exception as e:
        logger.error(f"KB search failed: {e}")
        return []


# ── Property profile search (semantic matching) ──

def add_property_profiles(texts: List[str], metadatas: Optional[List[dict]] = None, ids: Optional[List[str]] = None):
    """Add property profile documents to the property_profiles collection"""
    collection = get_property_collection()
    if collection is None:
        return

    if ids is None:
        import uuid
        ids = [str(uuid.uuid4()) for _ in texts]

    if metadatas is None:
        metadatas = [{"source": "property"} for _ in texts]

    collection.add(documents=texts, metadatas=metadatas, ids=ids)
    logger.info(f"🏠 Added {len(texts)} property profiles to ChromaDB")


def search_property_profiles(query: str, top_k: int = 10) -> List[Dict[str, Any]]:
    """Semantic search for property profiles by lifestyle query"""
    collection = get_property_collection()
    if collection is None or collection.count() == 0:
        return []

    try:
        results = collection.query(
            query_texts=[query],
            n_results=min(top_k, collection.count()),
        )

        output = []
        for i, doc in enumerate(results["documents"][0]):
            distance = results["distances"][0][i] if results.get("distances") else 0
            score = max(0, 1 - distance)  # cosine distance → similarity
            metadata = results["metadatas"][0][i] if results.get("metadatas") else {}
            output.append({
                "content": doc,
                "score": round(score, 4),
                "project_id": metadata.get("project_id", ""),
                "project_name": metadata.get("project_name", ""),
                "price_min": metadata.get("price_min", 0),
                "price_max": metadata.get("price_max", 0),
                "metadata": metadata,
            })

        return output

    except Exception as e:
        logger.error(f"Property profile search failed: {e}")
        return []


def reset_property_profiles():
    """Delete all property profiles (used when re-seeding)"""
    global _property_collection
    client = _get_chroma_client()
    if client is None:
        return
    try:
        client.delete_collection("property_profiles")
        _property_collection = None
        logger.info("🗑️ Property profiles collection reset")
    except Exception:
        pass


def reset_all_collections():
    """Delete all collections (used when switching embedding model)."""
    global _collection, _property_collection
    client = _get_chroma_client()
    if client is None:
        return
    for name in ["real_estate_kb", "property_profiles"]:
        try:
            client.delete_collection(name)
            logger.info(f"🗑️ Deleted collection: {name}")
        except Exception:
            pass
    _collection = None
    _property_collection = None
