
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from catalog.service import CatalogService


class HybridProductSearch:

    def __init__(self):

        self.catalog = CatalogService()
        self.products = self.catalog.all_products()

        self.documents = [
            self.normalize_text(
                f"{p['code']} {p['name']} {p['description']} {p['category']}"
            )
            for p in self.products
        ]

        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english"
        )

        self.product_matrix = self.vectorizer.fit_transform(
            self.documents
        )

    def normalize_text(self, text):

        text = text.lower()
        text = re.sub(r'(\d+)\.0\s*mm', r'\1mm', text)
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    def keyword_search(self, query):

        query = self.normalize_text(query)
        query_clean = re.sub(r'[^a-z0-9]', '', query)

        aliases = {
            "hard": ["safety"],
            "hat": ["helmet"],
            "vents": ["vented"],
            "elcb": ["rccb"],
            "rust": ["penetrating"],
            "loosener": ["lubricant"],
            "disposable": ["nitrile"],
            "hand": ["gloves"],
            "protection": ["safety"],
            "fluorescent": ["high"],
            "worker": ["visibility"],
            "jacket": ["vest"],
            "spike": ["surge"],
            "arrestor": ["arrester"],
            "switchboard": ["distribution"],
            "dynabolt": ["anchor", "bolt"]
        }

        stop_words = {
            "with", "the", "a", "an", "for", "can"
        }

        original_tokens = [
            token
            for token in re.findall(r'[a-z0-9]+', query)
            if token not in stop_words
        ]

        query_tokens = set(original_tokens)

        for token in original_tokens:
            query_tokens.update(aliases.get(token, []))

        results = []

        for product in self.products:

            name = self.normalize_text(product["name"])
            code = self.normalize_text(product["code"])
            description = self.normalize_text(product["description"])

            name_clean = re.sub(r'[^a-z0-9]', '', name)
            code_clean = re.sub(r'[^a-z0-9]', '', code)

            name_tokens = set(re.findall(r'[a-z0-9]+', name))
            code_tokens = set(re.findall(r'[a-z0-9]+', code))
            description_tokens = set(
                re.findall(r'[a-z0-9]+', description)
            )

            score = 0.0

            if query_clean == code_clean:
                score = 1.0

            elif query_clean in code_clean:
                score = 0.9

            elif query_clean in name_clean:
                score = 0.85

            elif query_tokens:

                searchable_tokens = (
                    name_tokens |
                    code_tokens |
                    description_tokens
                )

                matches = query_tokens & searchable_tokens

                score = len(matches) / len(query_tokens)
                score = min(score * 0.8, 0.8)

            if score > 0:

                results.append({
                    "product": product,
                    "keyword_score": score
                })

        return sorted(
            results,
            key=lambda x: x["keyword_score"],
            reverse=True
        )

    def semantic_search(self, query):

        query = self.normalize_text(query)

        aliases = {
            "hard": "safety",
            "hat": "helmet",
            "vents": "vented",
            "elcb": "rccb",
            "rust": "penetrating",
            "loosener": "lubricant",
            "disposable": "nitrile",
            "hand": "gloves",
            "protection": "safety",
            "fluorescent": "high visibility",
            "worker": "visibility",
            "jacket": "vest",
            "spike": "surge",
            "arrestor": "arrester",
            "switchboard": "distribution",
            "dynabolt": "anchor bolt"
        }

        tokens = re.findall(r'[a-z0-9]+', query)

        expanded_query = query + " " + " ".join(
            aliases[token]
            for token in tokens
            if token in aliases
        )

        query_vector = self.vectorizer.transform(
            [expanded_query]
        )

        similarities = cosine_similarity(
            query_vector,
            self.product_matrix
        )[0]

        results = []

        for index, score in enumerate(similarities):

            results.append({
                "product": self.products[index],
                "semantic_score": float(score)
            })

        return sorted(
            results,
            key=lambda x: x["semantic_score"],
            reverse=True
        )

    def hybrid_search(self, query, limit=5):

        keyword_results = self.keyword_search(query)
        semantic_results = self.semantic_search(query)

        keyword_scores = {
            item["product"]["id"]: item["keyword_score"]
            for item in keyword_results
        }

        semantic_scores = {
            item["product"]["id"]: item["semantic_score"]
            for item in semantic_results
        }

        results = []
        normalized_query = self.normalize_text(query)

        for product in self.products:

            product_id = product["id"]

            keyword_score = keyword_scores.get(
                product_id, 0.0
            )

            semantic_score = semantic_scores.get(
                product_id, 0.0
            )

            final_score = (
                0.6 * keyword_score +
                0.4 * semantic_score
            )

            normalized_code = self.normalize_text(
                product["code"]
            )

            # Bonus for an exact product code match
            if normalized_query == normalized_code:
                final_score += 0.25

            # Agreement bonus for sufficiently strong matches
            if keyword_score >= 0.5 and semantic_score >= 0.1:
                final_score += 0.10

            results.append({
                "product": product,
                "keyword_score": keyword_score,
                "semantic_score": semantic_score,
                "final_score": min(final_score, 1.0)
            })

        relevant_results = [
            item for item in results
            if item["final_score"] > 0
        ]

        return sorted(
            relevant_results,
            key=lambda x: x["final_score"],
            reverse=True
        )[:limit]
