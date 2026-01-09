"""
Semantic understanding for natural language queries
Understands user intent semantically, not just keyword matching
"""
from typing import Dict, Optional, Tuple
import numpy as np
from src.logger import setup_logger

logger = setup_logger(__name__)

# Try to import sentence-transformers
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

# Try to import sklearn for fallback
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class SemanticUnderstanding:
    """
    Semantic understanding engine
    Understands user intent naturally using semantic similarity
    """
    
    def __init__(self):
        self.model = None
        self.tfidf = None
        
        # Initialize embedding model if available
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
                logger.info("Semantic understanding initialized with sentence-transformers")
            except Exception as e:
                logger.warning(f"Could not load sentence-transformers: {e}")
                self.model = None
        
        # Fallback to TF-IDF
        if not self.model and SKLEARN_AVAILABLE:
            self.tfidf = TfidfVectorizer(max_features=500, ngram_range=(1, 2))
            logger.info("Semantic understanding initialized with TF-IDF fallback")
    
    def understands_request_for_another_model(self, user_message: str, 
                                               context: Optional[Dict] = None) -> Tuple[bool, float]:
        """
        Understand if user is asking for another/different model
        Uses semantic similarity, not rigid keywords
        
        Args:
            user_message: User's message
            context: Conversation context (optional)
            
        Returns:
            Tuple of (is_requesting_another, confidence)
        """
        if not user_message or not user_message.strip():
            return False, 0.0
        
        user_lower = user_message.strip().lower()
        
        # Examples of how users might ask for another model
        # These are used for semantic comparison, not exact matching
        examples = [
            # French
            "donne un autre modèle",
            "je veux voir un autre modèle",
            "montre moi un autre modèle",
            "peux tu me donner un autre modèle",
            "j'aimerais voir un autre modèle",
            "un autre modèle s'il te plaît",
            "différent modèle",
            "autre voiture",
            "une autre voiture",
            "je veux un autre modèle",
            "autre modèle disponible",
            # English
            "give me another model",
            "show me another model",
            "I want to see another model",
            "can you give me another model",
            "I'd like to see another model",
            "another model please",
            "different model",
            "other car",
            "another car",
            "I want another model",
            "other available model"
        ]
        
        # Use semantic similarity
        if self.model:
            try:
                user_embedding = self.model.encode([user_lower])[0]
                example_embeddings = self.model.encode(examples)
                
                similarities = np.dot(example_embeddings, user_embedding) / (
                    np.linalg.norm(example_embeddings, axis=1) * np.linalg.norm(user_embedding)
                )
                
                max_similarity = float(np.max(similarities))
                # Threshold: 0.6 similarity means user is likely asking for another model
                is_requesting = max_similarity > 0.6
                confidence = min(max_similarity * 1.1, 1.0)
                
                logger.debug(f"Semantic understanding: 'another model' request detected: {is_requesting} (similarity: {max_similarity:.3f})")
                return is_requesting, confidence
                
            except Exception as e:
                logger.warning(f"Semantic understanding failed: {e}")
                return self._fallback_keyword_detection(user_lower)
        
        elif self.tfidf:
            try:
                all_texts = [user_lower] + examples
                tfidf_matrix = self.tfidf.fit_transform(all_texts)
                
                user_vector = tfidf_matrix[0:1]
                example_vectors = tfidf_matrix[1:]
                
                similarities = cosine_similarity(user_vector, example_vectors)[0]
                max_similarity = float(np.max(similarities))
                
                is_requesting = max_similarity > 0.4
                confidence = min(max_similarity * 1.2, 1.0)
                
                return is_requesting, confidence
                
            except Exception as e:
                logger.warning(f"TF-IDF understanding failed: {e}")
                return self._fallback_keyword_detection(user_lower)
        
        else:
            return self._fallback_keyword_detection(user_lower)
    
    def _fallback_keyword_detection(self, user_lower: str) -> Tuple[bool, float]:
        """Simple keyword fallback (last resort)"""
        keywords = [
            "un autre", "autre modele", "autre modèle", "different modele", 
            "another model", "different model", "autre voiture", "other car"
        ]
        
        matches = sum(1 for keyword in keywords if keyword in user_lower)
        if matches > 0:
            return True, 0.7
        return False, 0.3
    
    def understands_listing_request(self, user_message: str) -> Tuple[bool, float]:
        """
        Understand if user is asking for a list of models
        Uses semantic similarity
        
        Args:
            user_message: User's message
            
        Returns:
            Tuple of (is_listing_request, confidence)
        """
        if not user_message or not user_message.strip():
            return False, 0.0
        
        user_lower = user_message.strip().lower()
        
        # Examples of listing requests
        examples = [
            # French
            "quels sont les modèles",
            "liste des modèles",
            "quels modèles sont disponibles",
            "montre moi tous les modèles",
            "existe t il d'autres modèles",
            "quels modèles existent",
            "liste de modèles",
            "modèles disponibles",
            # English
            "what models are available",
            "list of models",
            "which models",
            "show me all models",
            "what models exist",
            "available models",
            "list models"
        ]
        
        # Use semantic similarity
        if self.model:
            try:
                user_embedding = self.model.encode([user_lower])[0]
                example_embeddings = self.model.encode(examples)
                
                similarities = np.dot(example_embeddings, user_embedding) / (
                    np.linalg.norm(example_embeddings, axis=1) * np.linalg.norm(user_embedding)
                )
                
                max_similarity = float(np.max(similarities))
                is_listing = max_similarity > 0.6
                confidence = min(max_similarity * 1.1, 1.0)
                
                return is_listing, confidence
                
            except Exception as e:
                logger.warning(f"Semantic listing detection failed: {e}")
                return False, 0.3
        
        elif self.tfidf:
            try:
                all_texts = [user_lower] + examples
                tfidf_matrix = self.tfidf.fit_transform(all_texts)
                
                user_vector = tfidf_matrix[0:1]
                example_vectors = tfidf_matrix[1:]
                
                similarities = cosine_similarity(user_vector, example_vectors)[0]
                max_similarity = float(np.max(similarities))
                
                is_listing = max_similarity > 0.4
                confidence = min(max_similarity * 1.2, 1.0)
                
                return is_listing, confidence
                
            except Exception as e:
                logger.warning(f"TF-IDF listing detection failed: {e}")
                return False, 0.3
        
        else:
            # Simple keyword fallback
            keywords = ["liste", "quels", "quelles", "existe", "disponibles", "list", "which", "what", "available"]
            if any(keyword in user_lower for keyword in keywords) and ("modèle" in user_lower or "model" in user_lower):
                return True, 0.7
            return False, 0.3
    
    def understands_category_request(self, user_message: str) -> Tuple[Optional[str], float]:
        """
        Understand what category user is asking for (economical, family, sporty, eco-friendly)
        Uses semantic similarity
        
        Args:
            user_message: User's message
            
        Returns:
            Tuple of (category_name or None, confidence)
        """
        if not user_message or not user_message.strip():
            return None, 0.0
        
        user_lower = user_message.strip().lower()
        
        # Category examples with semantic meaning
        category_examples = {
            "fuel_efficiency": [
                "économique", "pas cher", "bon marché", "budget", "peu cher",
                "economic", "cheap", "affordable", "budget-friendly",
                "je cherche une voiture économique", "voiture pas chère",
                "I want an economical car", "cheap car", "affordable vehicle"
            ],
            "family": [
                "familiale", "famille", "grande", "spacieuse", "pour la famille",
                "family", "spacious", "large", "for family",
                "je cherche une voiture familiale", "voiture pour famille",
                "I need a family car", "spacious car for family"
            ],
            "performance": [
                "sportive", "sport", "rapide", "puissante", "performante",
                "sporty", "fast", "powerful", "performance", "high performance",
                "je veux une voiture sportive", "voiture rapide",
                "I want a sporty car", "fast car", "powerful vehicle"
            ],
            "eco_friendly": [
                "écologique", "éco", "hybride", "électrique", "vert",
                "eco", "hybrid", "electric", "green", "environmentally friendly",
                "je cherche une voiture écologique", "voiture électrique",
                "I want an eco-friendly car", "electric car", "hybrid vehicle"
            ]
        }
        
        best_category = None
        best_confidence = 0.0
        
        for category, examples in category_examples.items():
            if self.model:
                try:
                    user_embedding = self.model.encode([user_lower])[0]
                    example_embeddings = self.model.encode(examples)
                    
                    similarities = np.dot(example_embeddings, user_embedding) / (
                        np.linalg.norm(example_embeddings, axis=1) * np.linalg.norm(user_embedding)
                    )
                    
                    max_similarity = float(np.max(similarities))
                    if max_similarity > best_confidence:
                        best_confidence = max_similarity
                        best_category = category
                except Exception as e:
                    logger.warning(f"Semantic category detection failed: {e}")
                    continue
            elif self.tfidf:
                try:
                    all_texts = [user_lower] + examples
                    tfidf_matrix = self.tfidf.fit_transform(all_texts)
                    
                    user_vector = tfidf_matrix[0:1]
                    example_vectors = tfidf_matrix[1:]
                    
                    similarities = cosine_similarity(user_vector, example_vectors)[0]
                    max_similarity = float(np.max(similarities))
                    
                    if max_similarity > best_confidence:
                        best_confidence = max_similarity
                        best_category = category
                except Exception as e:
                    logger.warning(f"TF-IDF category detection failed: {e}")
                    continue
        
        # Threshold: 0.5 similarity
        if best_confidence > 0.5:
            return best_category, min(best_confidence * 1.1, 1.0)
        
        return None, 0.3
    
    def understands_repair_issue(self, user_message: str) -> Tuple[list, float]:
        """
        Understand what repair issue user is describing
        Uses semantic similarity
        
        Args:
            user_message: User's message
            
        Returns:
            Tuple of (list of issue_types, confidence)
        """
        if not user_message or not user_message.strip():
            return [], 0.0
        
        user_lower = user_message.strip().lower()
        
        # Issue examples with semantic meaning
        issue_examples = {
            "battery": [
                "batterie", "ne démarre pas", "démarreur", "démarrage", "batterie morte",
                "battery", "won't start", "starter", "battery dead", "car won't start",
                "ma voiture ne démarre pas", "problème de batterie",
                "my car won't start", "battery problem"
            ],
            "brake_pads": [
                "frein", "freins", "freinage", "grincement", "sifflement", "freins qui grincent",
                "brake", "brakes", "squeaking", "brake noise", "brakes squeak",
                "mes freins grincent", "problème de freinage",
                "my brakes squeak", "brake problem"
            ],
            "oil_change": [
                "huile", "vidange", "moteur", "huile moteur", "changement d'huile",
                "oil", "engine oil", "oil change", "change oil",
                "je dois changer l'huile", "vidange nécessaire",
                "I need to change oil", "oil change needed"
            ],
            "transmission": [
                "transmission", "boîte de vitesses", "vitesse", "embrayage", "changement de vitesse",
                "gearbox", "clutch", "transmission problem", "gear shift",
                "problème de transmission", "boîte de vitesses",
                "transmission problem", "gearbox issue"
            ],
            "overheating": [
                "surchauffe", "surchauffe moteur", "température", "moteur chaud",
                "overheating", "engine overheating", "temperature", "engine hot",
                "ma voiture surchauffe", "moteur qui chauffe",
                "my car is overheating", "engine overheating"
            ]
        }
        
        detected_issues = []
        overall_confidence = 0.0
        
        for issue_type, examples in issue_examples.items():
            if self.model:
                try:
                    user_embedding = self.model.encode([user_lower])[0]
                    example_embeddings = self.model.encode(examples)
                    
                    similarities = np.dot(example_embeddings, user_embedding) / (
                        np.linalg.norm(example_embeddings, axis=1) * np.linalg.norm(user_embedding)
                    )
                    
                    max_similarity = float(np.max(similarities))
                    if max_similarity > 0.5:  # Threshold
                        detected_issues.append(issue_type)
                        overall_confidence = max(overall_confidence, max_similarity)
                except Exception as e:
                    logger.warning(f"Semantic issue detection failed: {e}")
                    continue
            elif self.tfidf:
                try:
                    all_texts = [user_lower] + examples
                    tfidf_matrix = self.tfidf.fit_transform(all_texts)
                    
                    user_vector = tfidf_matrix[0:1]
                    example_vectors = tfidf_matrix[1:]
                    
                    similarities = cosine_similarity(user_vector, example_vectors)[0]
                    max_similarity = float(np.max(similarities))
                    
                    if max_similarity > 0.4:  # Lower threshold for TF-IDF
                        detected_issues.append(issue_type)
                        overall_confidence = max(overall_confidence, max_similarity)
                except Exception as e:
                    logger.warning(f"TF-IDF issue detection failed: {e}")
                    continue
        
        if detected_issues:
            return detected_issues, min(overall_confidence * 1.1, 1.0)
        
        return [], 0.3


