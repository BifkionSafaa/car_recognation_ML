-- =============================================
-- SCRIPT POUR VÉRIFIER LES DONNÉES POSTGRESQL
-- =============================================

-- 1. Lister toutes les tables
\dt

-- 2. Vérifier le nombre de détections
SELECT COUNT(*) as total_detections FROM detections;

-- 3. Voir les dernières détections (10 plus récentes)
SELECT 
    id,
    original_filename,
    avg_confidence,
    detection_count,
    created_at
FROM detections
ORDER BY created_at DESC
LIMIT 10;

-- 4. Voir les détails des détections avec marque/modèle
SELECT 
    d.id,
    d.original_filename,
    d.created_at,
    dd.predicted_brand,
    dd.predicted_model,
    dd.bbox_confidence,
    dd.brand_confidence
FROM detections d
LEFT JOIN detection_details dd ON d.id = dd.detection_id
ORDER BY d.created_at DESC
LIMIT 10;

-- 5. Compter les détections par marque
SELECT 
    COALESCE(dd.predicted_brand, 'Non spécifié') as brand,
    COUNT(*) as count
FROM detections d
LEFT JOIN detection_details dd ON d.id = dd.detection_id
GROUP BY dd.predicted_brand
ORDER BY count DESC;

-- 6. Vérifier les données de chat
SELECT COUNT(*) as total_chats FROM chat_history;

SELECT 
    user_message,
    bot_response,
    detected_intent,
    created_at
FROM chat_history
ORDER BY created_at DESC
LIMIT 10;

-- 7. Statistiques générales
SELECT 
    (SELECT COUNT(*) FROM detections) as total_detections,
    (SELECT COUNT(*) FROM detection_details) as total_detection_details,
    (SELECT COUNT(*) FROM chat_history) as total_chats,
    (SELECT COUNT(*) FROM users) as total_users;

-- 8. Vérifier la structure d'une table
\d detections
\d detection_details

-- 9. Voir toutes les données d'une détection spécifique (remplacer 1 par l'ID)
SELECT * FROM detections WHERE id = 1;
SELECT * FROM detection_details WHERE detection_id = 1;



