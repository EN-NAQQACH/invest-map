"""Recherche locale des passages, limitée à la version autorisée."""
import math
import re
import unicodedata
from collections import Counter
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.passage import Passage


STOP_WORDS = set(
    "quel quelle quels quelles est sont le la les de des du dans pour avec sur un une "
    "et ou qui que quoi comment combien projet dossier document page information "
    "informations il elle ils elles ce cette ces son sa ses au aux a t en y".split()
)
SYNONYMS = {
    "capital": {"financement", "financer", "montant", "levee", "recherche"},
    "financement": {"financer", "montant", "levee", "capital"},
    "montant": {"financement", "financer", "levee", "capital"},
    "fondateur": {"equipe", "cofondateur"},
    "equipe": {"fondateur", "cofondateur"},
    "technologie": {"solution", "technique"},
    "solution": {"technologie", "technique"},
}


def tokens(value: str) -> List[str]:
    normalized = unicodedata.normalize("NFKD", value.lower())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    return [
        word.rstrip("sx")
        for word in re.findall(r"[a-z0-9]+", normalized)
        if len(word) > 2 and word not in STOP_WORDS
    ]


class VectorSearchService:
    def search_passages(
        self, db: Session, project_id: str, version_id: str, query: str, limit: int = 5
    ) -> List[Dict[str, Any]]:
        rows = (
            db.query(Passage, Document.file_name)
            .join(Document, Document.id == Passage.document_id)
            .filter(
                Passage.project_id == project_id,
                Passage.version_id == version_id,
                Document.project_id == project_id,
                Document.version_id == version_id,
                Document.processing_status == "completed",
            )
            .all()
        )
        if not rows:
            return []

        query_terms = set(tokens(query))
        document_terms = set().union(*(set(tokens(name)) for _, name in rows))
        query_terms -= document_terms
        expanded = set(query_terms)
        for term in query_terms:
            expanded.update(SYNONYMS.get(term, ()))
        corpus = [set(tokens(passage.content)) for passage, _ in rows]
        frequencies = Counter(term for terms in corpus for term in terms)

        scored = []
        for (passage, name), terms in zip(rows, corpus):
            matches = expanded & terms
            score = sum(
                math.log(1 + len(rows) / frequencies[term])
                * (1 if term in query_terms else 0.5)
                for term in matches
            )
            if score <= 0:
                continue
            scored.append({
                "passage_id": passage.id,
                "document_id": passage.document_id,
                "document_name": name,
                "page_number": passage.page_number,
                "content": passage.content,
                "score": score,
            })
        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:limit]


vector_search_service = VectorSearchService()
