"""
NLP patterns for intent detection - Enhanced patterns with confidence scoring
"""
from typing import Dict, List, Tuple
import re

# Try to import langdetect for better language detection
try:
    from langdetect import detect, LangDetectException
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False


class NLPPatterns:
    """
    Enhanced NLP patterns for intent detection
    Supports French and English with confidence scoring
    """
    
    def __init__(self):
        # Patterns with confidence weights
        # Format: (pattern, weight, is_regex)
        # Higher weight = more confidence
        self.intent_patterns = {
            "greet": {
                "fr": [
                    (r"^(bonjour|salut|bonsoir|bonne journée|coucou|hey|hello)$", 1.0, True),  # Exact match
                    (r"\b(bonjour|salut|bonsoir|bonne journée|coucou|hey|hello)\b", 1.0, True),  # Word boundary
                    (r"(bonjour|salut|bonsoir|bonne journée|coucou)", 0.9, True),  # Flexible match
                    (r"\b(ça va|comment allez-vous|comment vas-tu)\b", 0.8, True),
                    (r"\b(bon matin|bon après-midi)\b", 0.9, True),
                ],
                "en": [
                    (r"^(hello|hi|hey|greetings|good morning|good afternoon)$", 1.0, True),  # Exact match
                    (r"\b(hello|hi|hey|greetings|good morning|good afternoon)\b", 1.0, True),  # Word boundary
                    (r"(hello|hi|hey)", 0.9, True),  # Flexible match
                    (r"\b(how are you|how's it going|what's up)\b", 0.8, True),
                ]
            },
            "help": {
                "fr": [
                    (r"\b(aide|aider|assistance|support|peux-tu m'aider|comment)\b", 1.0, True),
                    (r"\b(que peux-tu faire|qu'est-ce que tu peux faire|fonctionnalités)\b", 0.9, True),
                    (r"\b(guide|tutoriel|explication)\b", 0.7, True),
                ],
                "en": [
                    (r"\b(help|assist|support|can you help|how can you help)\b", 1.0, True),
                    (r"\b(what can you do|capabilities|features)\b", 0.9, True),
                    (r"\b(guide|tutorial|explain)\b", 0.7, True),
                ]
            },
            "car_specs": {
                "fr": [
                    (r"\b(spécification|caractéristique|fiche technique|specs?)\b", 1.0, True),
                    (r"\b(quelle est|quelles sont|donne-moi|je veux savoir)\b.*\b(spec|caractéristique|technique)\b", 0.9, True),
                    (r"\b(consommation|puissance|moteur|vitesse max)\b", 0.8, True),
                    (r"\b(données techniques|informations techniques)\b", 0.9, True),
                    (r"\b(informations?|infos?|détails?)\b.*\b(sur|de|à propos)\b", 0.9, True),
                    (r"\b(parle-moi|dis-moi|raconte-moi)\b.*\b(sur|de)\b", 0.8, True),
                    # Patterns pour "donne moi sur [modèle]" ou "infos sur [modèle]"
                    (r"\b(donne|donnes?|donnez|donne-moi|donnes-moi|donnez-moi)\b.*\b(sur|de|à propos)\b", 0.95, True),
                    (r"\b(donne|donnes?|donnez)\b.*\b(moi|nous)\b.*\b(sur|de)\b", 0.95, True),
                    (r"\b(je veux|je voudrais|j'aimerais)\b.*\b(informations?|infos?|détails?|spécifications?)\b.*\b(sur|de|à propos)\b", 0.9, True),
                    # Pattern simple : "sur [modèle]" après une demande précédente
                    (r"\b(sur|de|à propos)\b", 0.7, True),  # Pattern faible mais utile avec contexte
                ],
                "en": [
                    (r"\b(specification|specs?|characteristics?|technical data)\b", 1.0, True),
                    (r"\b(what are|tell me|show me|give me)\b.*\b(specs?|specification)\b", 0.9, True),
                    (r"\b(consumption|power|engine|max speed)\b", 0.8, True),
                    (r"\b(can i have|i want|i need|i'd like)\b.*\b(information|info|details?|informations?)\b.*\b(about|on|for)\b", 0.95, True),
                    (r"\b(information|info|details?|informations?)\b.*\b(about|on|for)\b", 0.9, True),
                    (r"\b(tell me|show me|give me|i want to know)\b.*\b(about|on)\b", 0.85, True),
                    (r"\b(what.*about|what.*on|what.*for)\b", 0.8, True),
                    # Patterns pour "give me about [model]" or "info on [model]"
                    (r"\b(give|tell|show)\b.*\b(me|us)\b.*\b(about|on|for)\b", 0.95, True),
                    (r"\b(i want|i need|i'd like)\b.*\b(information|info|details?|specs?)\b.*\b(about|on|for)\b", 0.9, True),
                ]
            },
            "repair_diagnosis": {
                "fr": [
                    (r"\b(panne|en panne|tombe en panne|tombé en panne|suis tombé en panne|suis en panne|problème|réparation)\b", 1.0, True),
                    (r"\b(ne marche pas|ne démarre pas|ne fonctionne pas|ne tourne pas)\b", 0.9, True),
                    (r"\b(symptôme|diagnostic|diagnostiquer|réparer)\b", 0.9, True),
                    (r"\b(casse|brisé|endommagé|défectueux)\b", 0.8, True),
                    (r"\b(grince|fait du bruit|siffle|claque)\b", 0.7, True),
                ],
                "en": [
                    (r"\b(problem|broken|not working|won't start|repair)\b", 1.0, True),
                    (r"\b(symptom|diagnosis|diagnose|fix|broken)\b", 0.9, True),
                    (r"\b(squeak|noise|sound|grinding)\b", 0.7, True),
                ]
            },
            "recommendation": {
                "fr": [
                    (r"\b(recommandation|recommandez|conseil|meilleur|meilleure|suggestion)\b", 1.0, True),
                    (r"\b(quelle voiture|quel modèle|que me conseillez-vous)\b", 0.9, True),
                    (r"\b(je cherche|je veux|j'ai besoin)\b.*\b(voiture|véhicule)\b", 0.8, True),
                    (r"\b(économique|familiale|sportive|écologique)\b", 0.7, True),
                ],
                "en": [
                    (r"\b(recommendation|recommend|suggestion|advice|best)\b", 1.0, True),
                    (r"\b(what car|which model|what do you recommend)\b", 0.9, True),
                    (r"\b(i'm looking for|i want|i need)\b.*\b(car|vehicle)\b", 0.8, True),
                    (r"\b(economic|family|sporty|eco-friendly)\b", 0.7, True),
                ]
            },
            "image_analysis": {
                "fr": [
                    (r"\b(analyser|analyse|identifier|reconnaître|détecter)\b.*\b(image|photo|photo)\b", 1.0, True),
                    (r"\b(qu'est-ce que c'est|quelle voiture|quelle marque)\b.*\b(image|photo)\b", 0.9, True),
                    (r"\b(upload|télécharger|envoyer)\b.*\b(image|photo)\b", 0.8, True),
                ],
                "en": [
                    (r"\b(analyze|analyse|identify|recognize|detect)\b.*\b(image|photo|picture)\b", 1.0, True),
                    (r"\b(what is|what car|which car)\b.*\b(image|photo|picture)\b", 0.9, True),
                    (r"\b(upload|send|share)\b.*\b(image|photo|picture)\b", 0.8, True),
                ]
            }
        }
    
    def detect_language(self, text: str) -> str:
        """
        Detect language of text using langdetect library (with fallback to heuristic)

        Args:
            text: Input text

        Returns:
            "fr" or "en"
        """
        if not text or not text.strip():
            return "en"  # Default to English

        text_lower = text.lower().strip()
        
        # First check for common French greetings (high priority)
        french_greetings = ["bonjour", "salut", "bonsoir", "bonne journée", "coucou", "bon matin", "bon après-midi"]
        if any(greeting in text_lower for greeting in french_greetings):
            return "fr"
        
        # Check for common English greetings
        english_greetings = ["hello", "hi", "hey", "greetings", "good morning", "good afternoon", "good evening"]
        if any(greeting in text_lower for greeting in english_greetings):
            return "en"

        # Try using langdetect library (more accurate)
        if LANGDETECT_AVAILABLE:
            try:
                detected_lang = detect(text)
                # Map langdetect codes to our codes
                if detected_lang == 'fr':
                    return "fr"
                else:
                    return "en"  # Default to English for all other languages
            except (LangDetectException, Exception):
                # Fallback to heuristic if langdetect fails
                pass

        # Fallback: Simple heuristic method (original implementation)
        text_lower = text.lower()
        
        # French indicators - expanded list
        french_words = ["le", "la", "les", "de", "du", "des", "est", "sont", "une", "un", 
                       "je", "peux", "voir", "quelques", "informations", "sur", 
                       "pour", "avec", "dans", "par", "que", "qui", "quoi", "comment"]
        french_count = sum(1 for word in french_words if word in text_lower)

        # English indicators
        english_words = ["the", "is", "are", "a", "an", "and", "or", "but", "can", "i", 
                        "have", "some", "information", "about", "on", "for", "with"]
        english_count = sum(1 for word in english_words if word in text_lower)

        # Check for French-specific characters
        french_chars = ["é", "è", "ê", "à", "ç", "ù", "ô", "î", "û"]
        has_french_chars = any(char in text for char in french_chars)
        
        # Check for French phrases
        french_phrases = ["je peux", "je veux", "je suis", "sur", "quelques", "informations"]
        has_french_phrases = any(phrase in text_lower for phrase in french_phrases)

        if has_french_chars or has_french_phrases or french_count > english_count:
            return "fr"
        return "en"
    
    def match_patterns(self, text: str, intent: str, language: str = None) -> Tuple[float, List[str]]:
        """
        Match patterns for a specific intent

        Args:
            text: Input text
            intent: Intent to check
            language: Language code ("fr" or "en"), auto-detect if None

        Returns:
            Tuple of (confidence_score, matched_patterns)
        """
        if intent not in self.intent_patterns:
            return 0.0, []

        if language is None:
            language = self.detect_language(text)

        text_lower = text.lower().strip()
        patterns = self.intent_patterns[intent].get(language, [])
        
        # Also check patterns from other language if no patterns found for detected language
        if not patterns:
            other_language = "en" if language == "fr" else "fr"
            patterns = self.intent_patterns[intent].get(other_language, [])

        total_confidence = 0.0
        matched_patterns = []
        max_weight = 0.0

        for pattern, weight, is_regex in patterns:
            if is_regex:
                # Use re.search instead of re.findall for better matching
                if re.search(pattern, text_lower, re.IGNORECASE):
                    total_confidence += weight
                    matched_patterns.append(pattern)
                    max_weight = max(max_weight, weight)
            else:
                if pattern in text_lower:
                    total_confidence += weight
                    matched_patterns.append(pattern)
                    max_weight = max(max_weight, weight)

        # If we have matches, use the maximum weight (not average) for better confidence
        # This ensures that a single strong match gives high confidence
        if matched_patterns:
            # Use max weight if we have a match, but also consider multiple matches
            if len(matched_patterns) == 1:
                confidence = max_weight  # Single match: use its weight directly
            else:
                # Multiple matches: use average but boost it
                confidence = min(total_confidence / len(matched_patterns) * 1.2, 1.0)
        else:
            confidence = 0.0

        return min(confidence, 1.0), matched_patterns


        # English indicators
        english_words = ["the", "is", "are", "a", "an", "and", "or", "but", "can", "i", 
                        "have", "some", "information", "about", "on", "for", "with"]
        english_count = sum(1 for word in english_words if word in text_lower)

        # Check for French-specific characters
        french_chars = ["é", "è", "ê", "à", "ç", "ù", "ô", "î", "û"]
        has_french_chars = any(char in text for char in french_chars)
        
        # Check for French phrases
        french_phrases = ["je peux", "je veux", "je suis", "sur", "quelques", "informations"]
        has_french_phrases = any(phrase in text_lower for phrase in french_phrases)

        if has_french_chars or has_french_phrases or french_count > english_count:
            return "fr"
        return "en"
    
    def match_patterns(self, text: str, intent: str, language: str = None) -> Tuple[float, List[str]]:
        """
        Match patterns for a specific intent

        Args:
            text: Input text
            intent: Intent to check
            language: Language code ("fr" or "en"), auto-detect if None

        Returns:
            Tuple of (confidence_score, matched_patterns)
        """
        if intent not in self.intent_patterns:
            return 0.0, []

        if language is None:
            language = self.detect_language(text)

        text_lower = text.lower().strip()
        patterns = self.intent_patterns[intent].get(language, [])
        
        # Also check patterns from other language if no patterns found for detected language
        if not patterns:
            other_language = "en" if language == "fr" else "fr"
            patterns = self.intent_patterns[intent].get(other_language, [])

        total_confidence = 0.0
        matched_patterns = []
        max_weight = 0.0

        for pattern, weight, is_regex in patterns:
            if is_regex:
                # Use re.search instead of re.findall for better matching
                if re.search(pattern, text_lower, re.IGNORECASE):
                    total_confidence += weight
                    matched_patterns.append(pattern)
                    max_weight = max(max_weight, weight)
            else:
                if pattern in text_lower:
                    total_confidence += weight
                    matched_patterns.append(pattern)
                    max_weight = max(max_weight, weight)

        # If we have matches, use the maximum weight (not average) for better confidence
        # This ensures that a single strong match gives high confidence
        if matched_patterns:
            # Use max weight if we have a match, but also consider multiple matches
            if len(matched_patterns) == 1:
                confidence = max_weight  # Single match: use its weight directly
            else:
                # Multiple matches: use average but boost it
                confidence = min(total_confidence / len(matched_patterns) * 1.2, 1.0)
        else:
            confidence = 0.0

        return min(confidence, 1.0), matched_patterns


        # English indicators
        english_words = ["the", "is", "are", "a", "an", "and", "or", "but", "can", "i", 
                        "have", "some", "information", "about", "on", "for", "with"]
        english_count = sum(1 for word in english_words if word in text_lower)

        # Check for French-specific characters
        french_chars = ["é", "è", "ê", "à", "ç", "ù", "ô", "î", "û"]
        has_french_chars = any(char in text for char in french_chars)
        
        # Check for French phrases
        french_phrases = ["je peux", "je veux", "je suis", "sur", "quelques", "informations"]
        has_french_phrases = any(phrase in text_lower for phrase in french_phrases)

        if has_french_chars or has_french_phrases or french_count > english_count:
            return "fr"
        return "en"
    
    def match_patterns(self, text: str, intent: str, language: str = None) -> Tuple[float, List[str]]:
        """
        Match patterns for a specific intent

        Args:
            text: Input text
            intent: Intent to check
            language: Language code ("fr" or "en"), auto-detect if None

        Returns:
            Tuple of (confidence_score, matched_patterns)
        """
        if intent not in self.intent_patterns:
            return 0.0, []

        if language is None:
            language = self.detect_language(text)

        text_lower = text.lower().strip()
        patterns = self.intent_patterns[intent].get(language, [])
        
        # Also check patterns from other language if no patterns found for detected language
        if not patterns:
            other_language = "en" if language == "fr" else "fr"
            patterns = self.intent_patterns[intent].get(other_language, [])

        total_confidence = 0.0
        matched_patterns = []
        max_weight = 0.0

        for pattern, weight, is_regex in patterns:
            if is_regex:
                # Use re.search instead of re.findall for better matching
                if re.search(pattern, text_lower, re.IGNORECASE):
                    total_confidence += weight
                    matched_patterns.append(pattern)
                    max_weight = max(max_weight, weight)
            else:
                if pattern in text_lower:
                    total_confidence += weight
                    matched_patterns.append(pattern)
                    max_weight = max(max_weight, weight)

        # If we have matches, use the maximum weight (not average) for better confidence
        # This ensures that a single strong match gives high confidence
        if matched_patterns:
            # Use max weight if we have a match, but also consider multiple matches
            if len(matched_patterns) == 1:
                confidence = max_weight  # Single match: use its weight directly
            else:
                # Multiple matches: use average but boost it
                confidence = min(total_confidence / len(matched_patterns) * 1.2, 1.0)
        else:
            confidence = 0.0

        return min(confidence, 1.0), matched_patterns

