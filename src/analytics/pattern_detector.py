"""
Module de détection de patterns
Identifie des patterns et tendances dans les données de détection
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from collections import Counter
from src.logger import setup_logger

logger = setup_logger(__name__)


class PatternDetector:
    """
    Classe pour détecter des patterns dans les données de détection
    """
    
    def __init__(self):
        """Initialise le détecteur de patterns"""
        pass
    
    def detect_seasonality(self, detections: List) -> Dict:
        """
        Détecte la saisonnalité dans les détections (jour de la semaine, heure, etc.)
        
        Args:
            detections: Liste des détections historiques
            
        Returns:
            Dict avec patterns de saisonnalité détectés
        """
        if not detections:
            return {}
        
        weekday_counts = Counter()
        hour_counts = Counter()
        
        for detection in detections:
            if len(detection) > 5 and detection[5]:  # timestamp
                ts = detection[5]
                try:
                    if isinstance(ts, str):
                        dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                    elif isinstance(ts, datetime):
                        dt = ts
                    else:
                        continue
                    
                    weekday = dt.strftime('%A')
                    hour = dt.hour
                    
                    weekday_counts[weekday] += 1
                    hour_counts[hour] += 1
                except:
                    continue
        
        # Détecter le jour le plus actif
        most_active_day = weekday_counts.most_common(1)[0] if weekday_counts else None
        most_active_hour = hour_counts.most_common(1)[0] if hour_counts else None
        
        patterns = {}
        
        if most_active_day:
            total = sum(weekday_counts.values())
            percentage = (most_active_day[1] / total) * 100
            patterns["most_active_day"] = {
                "day": most_active_day[0],
                "count": most_active_day[1],
                "percentage": percentage,
                "all_days": dict(weekday_counts)
            }
        
        if most_active_hour:
            total = sum(hour_counts.values())
            percentage = (most_active_hour[1] / total) * 100
            patterns["most_active_hour"] = {
                "hour": most_active_hour[0],
                "count": most_active_hour[1],
                "percentage": percentage,
                "all_hours": dict(hour_counts)
            }
        
        return patterns
    
    def detect_brand_correlations(self, detections: List) -> List[Tuple[str, str, float]]:
        """
        Détecte les corrélations entre marques (marques souvent détectées ensemble)
        
        Args:
            detections: Liste des détections historiques
            
        Returns:
            Liste de tuples (brand1, brand2, correlation_score)
        """
        if not detections or len(detections) < 10:
            return []
        
        # Construire une timeline par jour
        daily_brands = {}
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
                    
                    if date not in daily_brands:
                        daily_brands[date] = []
                    daily_brands[date].append(brand)
                except:
                    continue
        
        # Calculer les corrélations
        all_brands = set()
        for brands in daily_brands.values():
            all_brands.update(brands)
        
        all_brands = list(all_brands)
        correlations = []
        
        for i, brand1 in enumerate(all_brands):
            for brand2 in all_brands[i+1:]:
                # Compter les jours où les deux marques apparaissent
                co_occurrences = sum(
                    1 for brands in daily_brands.values()
                    if brand1 in brands and brand2 in brands
                )
                total_days = len(daily_brands)
                
                if total_days > 0:
                    correlation = co_occurrences / total_days
                    if correlation > 0.1:  # Seuil minimum
                        correlations.append((brand1, brand2, correlation))
        
        # Trier par corrélation décroissante
        correlations.sort(key=lambda x: x[2], reverse=True)
        
        return correlations[:10]  # Top 10
    
    def detect_anomalies(self, detections: List) -> List[Dict]:
        """
        Détecte les anomalies dans les données (jours avec très peu/beaucoup de détections)
        
        Args:
            detections: Liste des détections historiques
            
        Returns:
            Liste de dicts avec anomalies détectées
        """
        if not detections or len(detections) < 5:
            return []
        
        # Construire les comptages quotidiens
        daily_counts = {}
        for detection in detections:
            if len(detection) > 5 and detection[5]:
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
        
        if len(daily_counts) < 3:
            return []
        
        counts = list(daily_counts.values())
        mean_count = np.mean(counts)
        std_count = np.std(counts)
        
        anomalies = []
        threshold = 2 * std_count  # 2 écarts-types
        
        for date, count in daily_counts.items():
            deviation = abs(count - mean_count)
            if deviation > threshold:
                anomaly_type = "spike" if count > mean_count else "drop"
                severity = "high" if deviation > 3 * std_count else "medium"
                
                anomalies.append({
                    "date": date,
                    "count": count,
                    "expected": round(mean_count, 1),
                    "deviation": round(deviation, 1),
                    "type": anomaly_type,
                    "severity": severity
                })
        
        # Trier par sévérité et date
        anomalies.sort(key=lambda x: (x["severity"] == "high", x["date"]), reverse=True)
        
        return anomalies
    
    def detect_growth_patterns(self, detections: List) -> Dict:
        """
        Détecte les patterns de croissance (marques en croissance, modèles populaires)
        
        Args:
            detections: Liste des détections historiques
            
        Returns:
            Dict avec patterns de croissance
        """
        if not detections or len(detections) < 10:
            return {}
        
        # Diviser en deux périodes (première moitié vs deuxième moitié)
        sorted_detections = sorted(
            detections,
            key=lambda x: x[5] if len(x) > 5 and x[5] else datetime.min
        )
        
        mid_point = len(sorted_detections) // 2
        first_half = sorted_detections[:mid_point]
        second_half = sorted_detections[mid_point:]
        
        # Compter les marques dans chaque période
        first_brands = Counter([d[2] for d in first_half if len(d) > 2 and d[2]])
        second_brands = Counter([d[2] for d in second_half if len(d) > 2 and d[2]])
        
        # Calculer la croissance
        growth_patterns = {}
        
        all_brands = set(first_brands.keys()) | set(second_brands.keys())
        
        for brand in all_brands:
            first_count = first_brands.get(brand, 0)
            second_count = second_brands.get(brand, 0)
            
            if first_count > 0:
                growth_rate = ((second_count - first_count) / first_count) * 100
            elif second_count > 0:
                growth_rate = 100  # Nouvelle marque
            else:
                continue
            
            if abs(growth_rate) > 10:  # Seuil de 10%
                growth_patterns[brand] = {
                    "first_period": first_count,
                    "second_period": second_count,
                    "growth_rate": round(growth_rate, 1),
                    "trend": "croissance" if growth_rate > 0 else "décroissance"
                }
        
        # Trier par taux de croissance
        growth_patterns = dict(sorted(
            growth_patterns.items(),
            key=lambda x: x[1]["growth_rate"],
            reverse=True
        ))
        
        return growth_patterns









