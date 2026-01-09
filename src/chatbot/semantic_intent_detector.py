"""
Semantic Intent Detection using embeddings - More natural understanding
"""
import re
from typing import Dict, Tuple, List, Optional
import numpy as np
from pathlib import Path
from src.logger import setup_logger

logger = setup_logger(__name__)

# Try to import sentence-transformers for semantic similarity
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence-transformers not available, falling back to keyword-based detection")

# Try to import sklearn for fallback similarity
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class SemanticIntentDetector:
    """
    Semantic intent detection using embeddings
    Understands user intent naturally without rigid patterns
    """
    
    def __init__(self):
        self.model = None
        self.tfidf = None
        self.intent_examples = self._load_intent_examples()
        
        # Initialize embedding model if available
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                # Use a multilingual model that supports French and English
                # This model is lightweight and works well for semantic similarity
                self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
                logger.info("Semantic intent detector initialized with sentence-transformers")
            except Exception as e:
                logger.warning(f"Could not load sentence-transformers model: {e}")
                logger.info("Falling back to TF-IDF for semantic detection")
                self.model = None
        
        # Fallback to TF-IDF if sentence-transformers not available
        if not self.model and SKLEARN_AVAILABLE:
            self.tfidf = TfidfVectorizer(max_features=1000, ngram_range=(1, 2))
            logger.info("Semantic intent detector initialized with TF-IDF fallback")
    
    def _load_intent_examples(self) -> Dict[str, List[str]]:
        """
        Load example phrases for each intent
        These represent natural ways users might express each intent
        """
        return {
            "car_specs": [
                # French examples
                "donne moi des informations sur",
                "quelles sont les caractéristiques de",
                "je veux savoir sur",
                "parle moi de",
                "spécifications de",
                "fiche technique",
                "caractéristiques techniques",
                "informations sur",
                "détails sur",
                "existe t il d'autres modèles",
                "quels sont les modèles",
                "liste des modèles",
                "autres modèles",
                # English examples
                "tell me about",
                "what are the specifications of",
                "I want to know about",
                "give me information about",
                "specifications for",
                "technical details",
                "what models are available",
                "list of models",
                "other models",
                "available models"
            ],
            "greet": [
                "bonjour", "salut", "hello", "hi", "hey",
                "bonsoir", "bonne journée", "coucou",
                "good morning", "good afternoon", "greetings"
            ],
            "help": [
                "aide", "help", "assistance", "support",
                "que peux-tu faire", "what can you do",
                "comment utiliser", "how to use"
            ],
            "repair_diagnosis": [
                # French - natural formulations
                "je suis tombé en panne",
                "ma voiture est en panne",
                "j'ai un problème avec ma voiture",
                "ma voiture ne démarre pas",
                "ma voiture ne fonctionne pas",
                "ma voiture ne marche pas",
                "j'ai une panne",
                "je suis en panne",
                "problème avec ma voiture",
                "réparation de ma voiture",
                "diagnostic de ma voiture",
                "ma voiture fait du bruit",
                "ma voiture surchauffe",
                "les freins font du bruit",
                "un voyant s'allume",
                "ma voiture ne tourne pas",
                "ma voiture est cassée",
                "ma voiture est brisée",
                "ma voiture est endommagée",
                # English - natural formulations
                "my car broke down",
                "I broke down",
                "my car won't start",
                "my car is not working",
                "my car has a problem",
                "I have a problem with my car",
                "my car needs repair",
                "car diagnosis",
                "my car makes noise",
                "my car overheats",
                "the brakes make noise",
                "a warning light comes on",
                "my car won't turn",
                "my car is broken",
                "my car is damaged",
                # Short keywords (fallback)
                "panne", "problème", "réparation", "diagnostic",
                "problem", "broken", "repair", "diagnosis"
            ],
            "recommendation": [
                "recommandation", "conseil", "suggestion",
                "recommendation", "advice", "suggestion",
                "quelle voiture", "what car", "meilleur",
                "best car", "je cherche", "I'm looking for"
            ],
            "image_analysis": [
                "analyser image", "identifier voiture",
                "analyze image", "identify car",
                "quelle voiture sur l'image", "what car in the image"
            ]
        }
    
    def detect_intent_semantic(self, user_input: str) -> Tuple[str, float]:
        """
        Detect intent using semantic similarity
        More natural understanding without rigid patterns
        
        Args:
            user_input: User message
            
        Returns:
            Tuple of (intent_name, confidence)
        """
        if not user_input or not user_input.strip():
            return "unknown", 0.0
        
        user_input = user_input.strip().lower()
        
        # Use sentence-transformers if available (best quality)
        if self.model:
            return self._detect_with_embeddings(user_input)
        
        # Fallback to TF-IDF similarity
        elif self.tfidf:
            return self._detect_with_tfidf(user_input)
        
        # Final fallback: keyword-based (simple but works)
        else:
            return self._detect_with_keywords(user_input)
    
    def _detect_with_embeddings(self, user_input: str) -> Tuple[str, float]:
        """Detect intent using sentence-transformers embeddings"""
        try:
            # Encode user input
            user_embedding = self.model.encode([user_input])[0]
            
            best_intent = "unknown"
            best_similarity = 0.0
            
            # Compare with all intent examples
            for intent, examples in self.intent_examples.items():
                # Encode all examples for this intent
                example_embeddings = self.model.encode(examples)
                
                # Calculate similarity with all examples
                similarities = np.dot(example_embeddings, user_embedding) / (
                    np.linalg.norm(example_embeddings, axis=1) * np.linalg.norm(user_embedding)
                )
                
                # Take the best match for this intent
                max_similarity = float(np.max(similarities))
                
                if max_similarity > best_similarity:
                    best_similarity = max_similarity
                    best_intent = intent
            
            # Threshold: 0.5 similarity is good enough
            confidence = min(best_similarity * 1.2, 1.0)  # Slight boost
            if best_similarity < 0.5:
                return "unknown", 0.3
            
            logger.debug(f"Semantic intent detected: {best_intent} (similarity: {best_similarity:.3f})")
            return best_intent, confidence
            
        except Exception as e:
            logger.error(f"Error in semantic detection: {e}")
            return self._detect_with_keywords(user_input)
    
    def _detect_with_tfidf(self, user_input: str) -> Tuple[str, float]:
        """Detect intent using TF-IDF similarity (fallback)"""
        try:
            # Prepare all examples
            all_texts = [user_input]
            intent_labels = ["user_input"]
            
            for intent, examples in self.intent_examples.items():
                all_texts.extend(examples)
                intent_labels.extend([intent] * len(examples))
            
            # Fit and transform
            tfidf_matrix = self.tfidf.fit_transform(all_texts)
            
            # Get user input vector
            user_vector = tfidf_matrix[0:1]
            
            # Compare with each intent's examples
            best_intent = "unknown"
            best_similarity = 0.0
            
            current_idx = 1
            for intent, examples in self.intent_examples.items():
                intent_vectors = tfidf_matrix[current_idx:current_idx + len(examples)]
                similarities = cosine_similarity(user_vector, intent_vectors)[0]
                max_similarity = float(np.max(similarities))
                
                if max_similarity > best_similarity:
                    best_similarity = max_similarity
                    best_intent = intent
                
                current_idx += len(examples)
            
            confidence = min(best_similarity * 1.2, 1.0)
            if best_similarity < 0.3:
                return "unknown", 0.3
            
            return best_intent, confidence
            
        except Exception as e:
            logger.error(f"Error in TF-IDF detection: {e}")
            return self._detect_with_keywords(user_input)
    
    def _detect_with_keywords(self, user_input: str) -> Tuple[str, float]:
        """Simple keyword-based fallback"""
        user_lower = user_input.lower()
        
        intent_scores = {}
        for intent, examples in self.intent_examples.items():
            matches = sum(1 for example in examples if example.lower() in user_lower)
            if matches > 0:
                # Score based on number of matches and length
                score = min(matches / len(examples) * 2, 1.0)
                intent_scores[intent] = score
        
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            best_score = intent_scores[best_intent]
            return best_intent, best_score
        
        return "unknown", 0.3


