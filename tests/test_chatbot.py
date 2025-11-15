"""
Tests for the chatbot system
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chatbot.chatbot_core import CarRecognitionChatbot
from src.chatbot.intent_detector import IntentDetector
from src.chatbot.nlp_engine import NLPEngine

def test_intent_detection():
    """Test intent detection"""
    detector = IntentDetector()
    
    intent, confidence = detector.detect_intent("hello")
    assert isinstance(intent, str)
    assert isinstance(confidence, float)
    assert 0.0 <= confidence <= 1.0
    print("✓ Intent detection test passed")

def test_nlp_engine():
    """Test NLP engine"""
    nlp = NLPEngine()
    
    entities = nlp.extract_entities("Tell me about BMW 3 Series")
    assert isinstance(entities, dict)
    assert "brands" in entities
    assert "models" in entities
    assert "issues" in entities
    print("✓ NLP engine test passed")

def test_chatbot():
    """Test chatbot"""
    chatbot = CarRecognitionChatbot()
    
    result = chatbot.process_message("Hello, can you help me?")
    assert result["success"]
    assert "response" in result
    assert len(result["response"]) > 0
    print("✓ Chatbot test passed")

if __name__ == "__main__":
    test_intent_detection()
    test_nlp_engine()
    test_chatbot()
    print("\nAll chatbot tests passed!")
