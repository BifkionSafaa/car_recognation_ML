"""
Modular intent handlers for the chatbot
"""
from src.chatbot.handlers.greet_handler import GreetHandler
from src.chatbot.handlers.help_handler import HelpHandler
from src.chatbot.handlers.car_specs_handler import CarSpecsHandler
from src.chatbot.handlers.repair_handler import RepairHandler
from src.chatbot.handlers.recommendation_handler import RecommendationHandler
from src.chatbot.handlers.image_analysis_handler import ImageAnalysisHandler
from src.chatbot.handlers.unknown_handler import UnknownHandler

__all__ = [
    'GreetHandler',
    'HelpHandler',
    'CarSpecsHandler',
    'RepairHandler',
    'RecommendationHandler',
    'ImageAnalysisHandler',
    'UnknownHandler'
]










