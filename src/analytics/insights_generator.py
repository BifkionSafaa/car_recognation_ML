"""
Générateur d'insights automatiques
Génère des insights intelligents basés sur les données
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import Counter
from src.analytics.predictive_analytics import PredictiveAnalytics
from src.analytics.pattern_detector import PatternDetector
from src.logger import setup_logger

logger = setup_logger(__name__)


class InsightsGenerator:
    """
    Classe pour générer des insights automatiques à partir des données
    """
    
    def __init__(self):
        """Initialise le générateur d'insights"""
        self.predictive = PredictiveAnalytics()
        self.pattern_detector = PatternDetector()
    
    def generate_insights(self, detections: List) -> List[Dict]:
        """
        Génère une liste d'insights automatiques
        
        Args:
            detections: Liste des détections historiques
            
        Returns:
            Liste de dicts avec insights (type, message, priority, icon)
        """
        if not detections:
            return [{
                "type": "info",
                "message": "Pas encore assez de données pour générer des insights. Effectuez quelques détections pour commencer.",
                "priority": "low",
                "icon": "ℹ️"
            }]
        
        insights = []
        
        # 1. Insight sur le volume de détections
        volume_insight = self._generate_volume_insight(detections)
        if volume_insight:
            insights.append(volume_insight)
        
        # 2. Insight sur les tendances de marques
        brand_insights = self._generate_brand_insights(detections)
        insights.extend(brand_insights)
        
        # 3. Insight sur la confiance
        confidence_insight = self._generate_confidence_insight(detections)
        if confidence_insight:
            insights.append(confidence_insight)
        
        # 4. Insight sur les patterns temporels
        pattern_insights = self._generate_pattern_insights(detections)
        insights.extend(pattern_insights)
        
        # 5. Insight sur les anomalies
        anomaly_insights = self._generate_anomaly_insights(detections)
        insights.extend(anomaly_insights)
        
        # 6. Insight sur les prédictions
        prediction_insights = self._generate_prediction_insights(detections)
        insights.extend(prediction_insights)
        
        # Trier par priorité
        priority_order = {"high": 3, "medium": 2, "low": 1}
        insights.sort(key=lambda x: priority_order.get(x.get("priority", "low"), 0), reverse=True)
        
        return insights[:10]  # Limiter à 10 insights
    
    def _generate_volume_insight(self, detections: List) -> Optional[Dict]:
        """Génère un insight sur le volume de détections"""
        if len(detections) < 2:
            return None
        
        # Comparer les 7 derniers jours vs les 7 jours précédents
        now = datetime.now()
        week_ago = now - timedelta(days=7)
        two_weeks_ago = now - timedelta(days=14)
        
        recent_count = sum(1 for d in detections 
                          if len(d) > 5 and d[5] and 
                          self._parse_timestamp(d[5]) >= week_ago)
        previous_count = sum(1 for d in detections 
                            if len(d) > 5 and d[5] and 
                            two_weeks_ago <= self._parse_timestamp(d[5]) < week_ago)
        
        if previous_count > 0:
            change = ((recent_count - previous_count) / previous_count) * 100
            
            if abs(change) > 10:
                trend = "augmentation" if change > 0 else "diminution"
                return {
                    "type": "trend",
                    "message": f"📈 Volume de détections en {trend} de {abs(change):.1f}% cette semaine ({recent_count} vs {previous_count} la semaine précédente)",
                    "priority": "medium" if abs(change) > 20 else "low",
                    "icon": "📈" if change > 0 else "📉"
                }
        
        return None
    
    def _generate_brand_insights(self, detections: List) -> List[Dict]:
        """Génère des insights sur les marques"""
        insights = []
        
        # Marque la plus détectée
        brands = [d[2] for d in detections if len(d) > 2 and d[2]]
        if brands:
            brand_counts = Counter(brands)
            top_brand, top_count = brand_counts.most_common(1)[0]
            total = len(brands)
            percentage = (top_count / total) * 100
            
            insights.append({
                "type": "brand",
                "message": f"🏆 {top_brand} est la marque la plus détectée ({top_count} fois, {percentage:.1f}% du total)",
                "priority": "low",
                "icon": "🏆"
            })
        
        # Patterns de croissance
        growth_patterns = self.pattern_detector.detect_growth_patterns(detections)
        if growth_patterns:
            # Top 3 en croissance
            growing_brands = [
                (brand, data) for brand, data in growth_patterns.items()
                if data["trend"] == "croissance" and data["growth_rate"] > 20
            ][:3]
            
            for brand, data in growing_brands:
                insights.append({
                    "type": "growth",
                    "message": f"🚀 {brand} montre une croissance de {data['growth_rate']:.1f}% (de {data['first_period']} à {data['second_period']} détections)",
                    "priority": "medium",
                    "icon": "🚀"
                })
        
        return insights
    
    def _generate_confidence_insight(self, detections: List) -> Optional[Dict]:
        """Génère un insight sur la confiance"""
        confidences = [d[4] for d in detections if len(d) > 4 and d[4] is not None]
        
        if not confidences or len(confidences) < 2:
            return None
        
        avg_confidence = sum(confidences) / len(confidences)
        
        # Comparer avec la semaine précédente
        now = datetime.now()
        week_ago = now - timedelta(days=7)
        
        recent_conf = [d[4] for d in detections 
                      if len(d) > 5 and d[4] is not None and d[5] and
                      self._parse_timestamp(d[5]) >= week_ago]
        previous_conf = [d[4] for d in detections 
                        if len(d) > 5 and d[4] is not None and d[5] and
                        self._parse_timestamp(d[5]) < week_ago]
        
        if previous_conf and recent_conf:
            recent_avg = sum(recent_conf) / len(recent_conf)
            previous_avg = sum(previous_conf) / len(previous_conf)
            change = recent_avg - previous_avg
            
            if abs(change) > 0.05:  # 5% de changement
                trend = "amélioration" if change > 0 else "dégradation"
                return {
                    "type": "confidence",
                    "message": f"📊 Confiance moyenne en {trend} : {avg_confidence:.1%} (changement de {abs(change):.1%} cette semaine)",
                    "priority": "high" if change < -0.1 else "medium",
                    "icon": "📊"
                }
        
        if avg_confidence < 0.5:
            return {
                "type": "warning",
                "message": f"⚠️ Confiance moyenne faible ({avg_confidence:.1%}). Vérifiez la qualité des images uploadées.",
                "priority": "high",
                "icon": "⚠️"
            }
        
        return None
    
    def _generate_pattern_insights(self, detections: List) -> List[Dict]:
        """Génère des insights sur les patterns temporels"""
        insights = []
        
        seasonality = self.pattern_detector.detect_seasonality(detections)
        
        if "most_active_day" in seasonality:
            day_data = seasonality["most_active_day"]
            if day_data["percentage"] > 20:  # Plus de 20% des détections
                day_name = self._translate_day(day_data["day"])
                insights.append({
                    "type": "pattern",
                    "message": f"📅 {day_name} est le jour le plus actif ({day_data['percentage']:.1f}% des détections)",
                    "priority": "low",
                    "icon": "📅"
                })
        
        if "most_active_hour" in seasonality:
            hour_data = seasonality["most_active_hour"]
            if hour_data["percentage"] > 15:  # Plus de 15% des détections
                insights.append({
                    "type": "pattern",
                    "message": f"🕐 L'heure de pointe est {hour_data['hour']}h ({hour_data['percentage']:.1f}% des détections)",
                    "priority": "low",
                    "icon": "🕐"
                })
        
        return insights
    
    def _generate_anomaly_insights(self, detections: List) -> List[Dict]:
        """Génère des insights sur les anomalies"""
        insights = []
        
        anomalies = self.pattern_detector.detect_anomalies(detections)
        
        for anomaly in anomalies[:3]:  # Top 3 anomalies
            if anomaly["severity"] == "high":
                message = f"🔍 Anomalie détectée le {anomaly['date']}: {anomaly['count']} détections (attendu: {anomaly['expected']:.0f})"
                insights.append({
                    "type": "anomaly",
                    "message": message,
                    "priority": "high",
                    "icon": "🔍"
                })
        
        return insights
    
    def _generate_prediction_insights(self, detections: List) -> List[Dict]:
        """Génère des insights basés sur les prédictions"""
        insights = []
        
        # Prédiction de volume
        volume_pred = self.predictive.predict_detection_volume(detections, days_ahead=7)
        if volume_pred and volume_pred.get("confidence", 0) > 0.5:
            trend = volume_pred.get("trend", "stable")
            if trend != "stable":
                insights.append({
                    "type": "prediction",
                    "message": f"🔮 Prédiction: Volume de détections en {trend} pour la semaine prochaine (environ {volume_pred['predicted_total']:.0f} détections attendues)",
                    "priority": "medium",
                    "icon": "🔮"
                })
        
        # Prédiction de marques
        brand_preds = self.predictive.predict_brand_trends(detections, days_ahead=7)
        if brand_preds:
            top_predicted = list(brand_preds.items())[:1]
            for brand, data in top_predicted:
                if data.get("confidence", 0) > 0.5 and data.get("trend") != "stable":
                    insights.append({
                        "type": "prediction",
                        "message": f"🔮 {brand} devrait être la marque la plus détectée la semaine prochaine (tendance: {data['trend']})",
                        "priority": "low",
                        "icon": "🔮"
                    })
        
        return insights
    
    def _parse_timestamp(self, ts) -> Optional[datetime]:
        """Parse un timestamp en datetime"""
        try:
            if isinstance(ts, str):
                return datetime.fromisoformat(ts.replace('Z', '+00:00'))
            elif isinstance(ts, datetime):
                return ts
        except:
            pass
        return None
    
    def _translate_day(self, day_en: str) -> str:
        """Traduit le jour en français"""
        translation = {
            "Monday": "Lundi",
            "Tuesday": "Mardi",
            "Wednesday": "Mercredi",
            "Thursday": "Jeudi",
            "Friday": "Vendredi",
            "Saturday": "Samedi",
            "Sunday": "Dimanche"
        }
        return translation.get(day_en, day_en)
    
    def generate_comparison_suggestions(self, detections: List) -> List[Dict]:
        """
        Génère des suggestions de comparaisons basées sur les corrélations
        
        Args:
            detections: Liste des détections historiques
            
        Returns:
            Liste de dicts avec suggestions de comparaisons
        """
        correlations = self.pattern_detector.detect_brand_correlations(detections)
        
        if not correlations:
            return []
        
        # Filtrer les corrélations significatives (> 20%)
        significant = [(b1, b2, corr) for b1, b2, corr in correlations if corr >= 0.2]
        
        suggestions = []
        for brand1, brand2, corr_score in significant[:5]:  # Top 5
            corr_percentage = corr_score * 100
            
            if corr_percentage >= 50:
                level = "très souvent"
            elif corr_percentage >= 30:
                level = "souvent"
            else:
                level = "parfois"
            
            suggestions.append({
                "brand1": brand1,
                "brand2": brand2,
                "correlation": corr_percentage,
                "level": level,
                "suggested_questions": [
                    f"Compare {brand1} et {brand2}",
                    f"Quelle est la différence entre {brand1} et {brand2} ?",
                    f"Recommandations de voitures similaires à {brand1} et {brand2}",
                    f"Spécifications techniques de {brand1} vs {brand2}"
                ]
            })
        
        return suggestions

