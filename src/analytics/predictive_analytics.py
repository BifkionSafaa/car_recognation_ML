"""
Module d'analyses prédictives
Prédit les tendances futures basées sur les données historiques
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from collections import Counter
from src.logger import setup_logger

logger = setup_logger(__name__)


class PredictiveAnalytics:
    """
    Classe pour effectuer des analyses prédictives sur les données de détection
    """
    
    def __init__(self):
        """Initialise le module d'analyses prédictives"""
        pass
    
    def predict_brand_trends(self, detections: List, days_ahead: int = 7) -> Dict:
        """
        Prédit les tendances de marques pour les prochains jours
        
        Args:
            detections: Liste des détections historiques
            days_ahead: Nombre de jours à prédire (défaut: 7)
            
        Returns:
            Dict avec prédictions par marque
        """
        if not detections or len(detections) < 3:
            return {}
        
        # Extraire les données temporelles
        brand_timeline = self._build_brand_timeline(detections)
        
        if not brand_timeline:
            return {}
        
        predictions = {}
        
        for brand, daily_counts in brand_timeline.items():
            if len(daily_counts) < 2:
                continue
            
            # Calculer la tendance (régression linéaire simple)
            dates = sorted(daily_counts.keys())
            counts = [daily_counts[date] for date in dates]
            
            # Convertir les dates en nombres (jours depuis la première date)
            first_date = dates[0]
            x = [(date - first_date).days for date in dates]
            
            # Régression linéaire simple
            if len(x) > 1:
                slope, intercept = np.polyfit(x, counts, 1)
                
                # Prédire pour les prochains jours
                last_date = dates[-1]
                future_dates = [last_date + timedelta(days=i+1) for i in range(days_ahead)]
                future_x = [(date - first_date).days for date in future_dates]
                future_counts = [max(0, int(slope * x_val + intercept)) for x_val in future_x]
                
                # Calculer la tendance (croissance/décroissance)
                trend = "croissance" if slope > 0.1 else "décroissance" if slope < -0.1 else "stable"
                
                predictions[brand] = {
                    "trend": trend,
                    "slope": float(slope),
                    "predicted_counts": future_counts,
                    "predicted_total": sum(future_counts),
                    "current_avg": np.mean(counts),
                    "confidence": min(1.0, len(counts) / 10.0)  # Plus de données = plus de confiance
                }
        
        # Trier par prédiction totale décroissante
        predictions = dict(sorted(
            predictions.items(),
            key=lambda x: x[1]["predicted_total"],
            reverse=True
        ))
        
        return predictions
    
    def predict_detection_volume(self, detections: List, days_ahead: int = 7) -> Dict:
        """
        Prédit le volume total de détections pour les prochains jours
        
        Args:
            detections: Liste des détections historiques
            days_ahead: Nombre de jours à prédire
            
        Returns:
            Dict avec prédictions de volume
        """
        if not detections:
            return {}
        
        # Construire la série temporelle
        daily_counts = {}
        for detection in detections:
            if len(detection) > 5 and detection[5]:  # timestamp
                ts = detection[5]
                try:
                    if isinstance(ts, str):
                        date = datetime.fromisoformat(ts.replace('Z', '+00:00')).date()
                    elif isinstance(ts, datetime):
                        date = ts.date()
                    else:
                        continue
                    daily_counts[date] = daily_counts.get(date, 0) + 1
                except:
                    continue
        
        if len(daily_counts) < 2:
            return {}
        
        dates = sorted(daily_counts.keys())
        counts = [daily_counts[date] for date in dates]
        
        # Régression linéaire
        first_date = dates[0]
        x = [(date - first_date).days for date in dates]
        slope, intercept = np.polyfit(x, counts, 1)
        
        # Prédictions
        last_date = dates[-1]
        future_dates = [last_date + timedelta(days=i+1) for i in range(days_ahead)]
        future_x = [(date - first_date).days for date in future_dates]
        future_counts = [max(0, int(slope * x_val + intercept)) for x_val in future_x]
        
        return {
            "current_avg": np.mean(counts),
            "predicted_daily": future_counts,
            "predicted_total": sum(future_counts),
            "trend": "croissance" if slope > 0.1 else "décroissance" if slope < -0.1 else "stable",
            "slope": float(slope),
            "confidence": min(1.0, len(counts) / 14.0)  # 2 semaines = confiance maximale
        }
    
    def predict_confidence_trend(self, detections: List, days_ahead: int = 7) -> Dict:
        """
        Prédit l'évolution de la confiance moyenne
        
        Args:
            detections: Liste des détections historiques
            days_ahead: Nombre de jours à prédire
            
        Returns:
            Dict avec prédictions de confiance
        """
        if not detections:
            return {}
        
        # Construire la série temporelle de confiance
        daily_confidence = {}
        for detection in detections:
            if len(detection) > 5 and detection[4] is not None and detection[5]:
                ts = detection[5]
                conf = detection[4]
                try:
                    if isinstance(ts, str):
                        date = datetime.fromisoformat(ts.replace('Z', '+00:00')).date()
                    elif isinstance(ts, datetime):
                        date = ts.date()
                    else:
                        continue
                    if date not in daily_confidence:
                        daily_confidence[date] = []
                    daily_confidence[date].append(conf)
                except:
                    continue
        
        if len(daily_confidence) < 2:
            return {}
        
        # Calculer moyenne par jour
        dates = sorted(daily_confidence.keys())
        avg_confidences = [np.mean(daily_confidence[date]) for date in dates]
        
        # Régression linéaire
        first_date = dates[0]
        x = [(date - first_date).days for date in dates]
        slope, intercept = np.polyfit(x, avg_confidences, 1)
        
        # Prédictions
        last_date = dates[-1]
        future_dates = [last_date + timedelta(days=i+1) for i in range(days_ahead)]
        future_x = [(date - first_date).days for date in future_dates]
        future_confidences = [max(0.0, min(1.0, slope * x_val + intercept)) for x_val in future_x]
        
        return {
            "current_avg": np.mean(avg_confidences),
            "predicted_avg": np.mean(future_confidences),
            "predicted_daily": future_confidences,
            "trend": "amélioration" if slope > 0.001 else "dégradation" if slope < -0.001 else "stable",
            "slope": float(slope),
            "confidence": min(1.0, len(dates) / 14.0)
        }
    
    def _build_brand_timeline(self, detections: List) -> Dict[str, Dict]:
        """
        Construit une timeline des détections par marque
        
        Returns:
            Dict[brand, Dict[date, count]]
        """
        brand_timeline = {}
        
        for detection in detections:
            if len(detection) > 5 and detection[2] and detection[5]:  # brand et timestamp
                brand = detection[2]
                ts = detection[5]
                
                try:
                    if isinstance(ts, str):
                        date = datetime.fromisoformat(ts.replace('Z', '+00:00')).date()
                    elif isinstance(ts, datetime):
                        date = ts.date()
                    else:
                        continue
                    
                    if brand not in brand_timeline:
                        brand_timeline[brand] = {}
                    brand_timeline[brand][date] = brand_timeline[brand].get(date, 0) + 1
                except:
                    continue
        
        return brand_timeline









