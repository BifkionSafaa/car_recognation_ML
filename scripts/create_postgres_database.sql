-- =============================================
-- CAR RECOGNITION PROJECT - DATABASE SCHEMA
-- =============================================
-- Base de données : PostgreSQL
-- Created: 2024-01-15
-- Version: 1.0
-- =============================================

-- Suppression des tables si elles existent (pour réinitialisation)
DROP TABLE IF EXISTS pdf_reports;
DROP TABLE IF EXISTS detection_details;
DROP TABLE IF EXISTS detections;
DROP TABLE IF EXISTS chat_history;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS car_models;
DROP TABLE IF EXISTS car_brands;
DROP TABLE IF EXISTS system_logs;
DROP TABLE IF EXISTS user_feedback;

-- =============================================
-- TABLE: users (Gestion des utilisateurs)
-- =============================================
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255), -- Optionnel pour authentification
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Index pour améliorer les performances
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);

-- =============================================
-- TABLE: car_brands (Référentiel des marques)
-- =============================================
CREATE TABLE car_brands (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    country VARCHAR(100),
    founded_year INTEGER,
    logo_url VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =============================================
-- TABLE: car_models (Référentiel des modèles)
-- =============================================
CREATE TABLE car_models (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER NOT NULL REFERENCES car_brands(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    generation VARCHAR(100),
    production_start INTEGER,
    production_end INTEGER,
    vehicle_type VARCHAR(50), -- 'berline', 'suv', 'coupe', etc.
    fuel_type VARCHAR(50), -- 'essence', 'diesel', 'electrique', 'hybride'
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Contrainte d'unicité
    UNIQUE(brand_id, name, generation)
);

-- Index pour les recherches
CREATE INDEX idx_car_models_brand_id ON car_models(brand_id);
CREATE INDEX idx_car_models_name ON car_models(name);
CREATE INDEX idx_car_models_vehicle_type ON car_models(vehicle_type);

-- =============================================
-- TABLE: detections (Détections principales)
-- =============================================
CREATE TABLE detections (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    original_filename VARCHAR(255) NOT NULL,
    processed_filename VARCHAR(255), -- Nom du fichier après traitement
    image_size INTEGER, -- Taille en bytes
    image_width INTEGER,
    image_height INTEGER,
    
    -- Métadonnées de traitement
    processing_time FLOAT NOT NULL, -- Temps en secondes
    detection_count INTEGER DEFAULT 0, -- Nombre de voitures détectées
    model_version VARCHAR(50) DEFAULT 'v1.0',
    
    -- Statistiques globales
    avg_confidence FLOAT,
    max_confidence FLOAT,
    
    -- Métadonnées
    ip_address INET, -- Adresse IP du client
    user_agent TEXT, -- Navigateur/device utilisateur
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Index pour performances
    CONSTRAINT fk_detections_user FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Index pour recherches et rapports
CREATE INDEX idx_detections_user_id ON detections(user_id);
CREATE INDEX idx_detections_created_at ON detections(created_at);
CREATE INDEX idx_detections_avg_confidence ON detections(avg_confidence);

-- =============================================
-- TABLE: detection_details (Détails par voiture détectée)
-- =============================================
CREATE TABLE detection_details (
    id SERIAL PRIMARY KEY,
    detection_id INTEGER NOT NULL REFERENCES detections(id) ON DELETE CASCADE,
    
    -- Résultats YOLO
    bbox_x1 INTEGER NOT NULL,
    bbox_y1 INTEGER NOT NULL,
    bbox_x2 INTEGER NOT NULL,
    bbox_y2 INTEGER NOT NULL,
    bbox_confidence FLOAT NOT NULL,
    
    -- Résultats CNN Classification
    brand_id INTEGER REFERENCES car_brands(id),
    model_id INTEGER REFERENCES car_models(id),
    
    -- Scores de confiance
    brand_confidence FLOAT,
    model_confidence FLOAT,
    
    -- Résultats bruts (pour debug)
    predicted_brand VARCHAR(100),
    predicted_model VARCHAR(100),
    all_predictions JSON, -- Toutes les prédictions avec scores
    
    -- Métadonnées
    car_color VARCHAR(50),
    orientation VARCHAR(20), -- 'front', 'side', 'back', 'angle'
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Contraintes
    CHECK (bbox_x1 >= 0 AND bbox_y1 >= 0),
    CHECK (bbox_x2 > bbox_x1 AND bbox_y2 > bbox_y1),
    CHECK (bbox_confidence >= 0 AND bbox_confidence <= 1),
    CHECK (brand_confidence >= 0 AND brand_confidence <= 1)
);

-- Index pour performances
CREATE INDEX idx_detection_details_detection_id ON detection_details(detection_id);
CREATE INDEX idx_detection_details_brand_id ON detection_details(brand_id);
CREATE INDEX idx_detection_details_model_id ON detection_details(model_id);
CREATE INDEX idx_detection_details_bbox_confidence ON detection_details(bbox_confidence);

-- =============================================
-- TABLE: chat_history (Historique des conversations)
-- =============================================
CREATE TABLE chat_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    session_id VARCHAR(100) NOT NULL, -- ID de session pour regrouper les messages
    
    -- Message utilisateur
    user_message TEXT NOT NULL,
    user_message_tokens INTEGER, -- Nombre de tokens (pour analytics)
    
    -- Réponse du bot
    bot_response TEXT NOT NULL,
    bot_response_tokens INTEGER,
    
    -- Métadonnées NLP
    detected_intent VARCHAR(100),
    detected_entities JSON, -- Marques, modèles, etc. détectés
    confidence_score FLOAT,
    
    -- Contexte de la conversation
    context_data JSON, -- Données contextuelles (marque en cours, etc.)
    is_follow_up BOOLEAN DEFAULT FALSE, -- Si c'est une suite de conversation
    
    -- Performance
    response_time FLOAT, -- Temps de réponse en secondes
    model_used VARCHAR(50), -- Modèle NLP utilisé
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index pour recherches
CREATE INDEX idx_chat_history_user_id ON chat_history(user_id);
CREATE INDEX idx_chat_history_session_id ON chat_history(session_id);
CREATE INDEX idx_chat_history_detected_intent ON chat_history(detected_intent);
CREATE INDEX idx_chat_history_created_at ON chat_history(created_at);

-- =============================================
-- TABLE: system_logs (Logs système)
-- =============================================
CREATE TABLE system_logs (
    id SERIAL PRIMARY KEY,
    log_level VARCHAR(20) NOT NULL, -- 'DEBUG', 'INFO', 'WARNING', 'ERROR'
    logger_name VARCHAR(100) NOT NULL, -- Nom du module
    message TEXT NOT NULL,
    details JSON, -- Données supplémentaires structurées
    
    -- Contexte
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    session_id VARCHAR(100),
    ip_address INET,
    
    -- Métadonnées techniques
    file_path VARCHAR(500),
    line_number INTEGER,
    function_name VARCHAR(100),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index pour recherche et maintenance
CREATE INDEX idx_system_logs_level ON system_logs(log_level);
CREATE INDEX idx_system_logs_created_at ON system_logs(created_at);
CREATE INDEX idx_system_logs_user_id ON system_logs(user_id);

-- =============================================
-- TABLE: user_feedback (Feedback utilisateurs)
-- =============================================
CREATE TABLE user_feedback (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    
    -- Référence à l'élément évalué
    reference_type VARCHAR(50) NOT NULL, -- 'detection', 'chat', 'system'
    reference_id INTEGER NOT NULL, -- ID de la détection ou conversation
    
    -- Évaluation
    rating INTEGER CHECK (rating >= 1 AND rating <= 5), -- 1-5 étoiles
    feedback_text TEXT,
    
    -- Catégorie de feedback
    category VARCHAR(100), -- 'accuracy', 'speed', 'usability', etc.
    
    -- Statut du feedback
    is_reviewed BOOLEAN DEFAULT FALSE,
    admin_notes TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_feedback_user_id ON user_feedback(user_id);
CREATE INDEX idx_user_feedback_reference ON user_feedback(reference_type, reference_id);
CREATE INDEX idx_user_feedback_rating ON user_feedback(rating);

-- =============================================
-- TABLE: pdf_reports (Rapports PDF générés)
-- =============================================
CREATE TABLE pdf_reports (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    detection_id INTEGER REFERENCES detections(id) ON DELETE SET NULL,
    
    -- Informations du rapport
    report_filename VARCHAR(255) NOT NULL,
    report_path VARCHAR(500), -- Chemin du fichier PDF sur le serveur
    file_size INTEGER, -- Taille en bytes
    
    -- Métadonnées
    num_cars_detected INTEGER DEFAULT 0,
    language VARCHAR(10) DEFAULT 'fr', -- 'fr' ou 'en'
    
    -- Contenu du rapport (pour recherche)
    report_summary TEXT, -- Résumé du rapport
    
    -- Statut
    is_active BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Contraintes
    CONSTRAINT fk_pdf_reports_user FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_pdf_reports_detection FOREIGN KEY (detection_id) REFERENCES detections(id)
);

-- Index pour recherches
CREATE INDEX idx_pdf_reports_user_id ON pdf_reports(user_id);
CREATE INDEX idx_pdf_reports_detection_id ON pdf_reports(detection_id);
CREATE INDEX idx_pdf_reports_created_at ON pdf_reports(created_at);
CREATE INDEX idx_pdf_reports_is_active ON pdf_reports(is_active);

-- =============================================
-- DONNÉES DE RÉFÉRENCE (Marques et Modèles)
-- =============================================

-- Insertion des marques principales
INSERT INTO car_brands (name, country, founded_year) VALUES
('BMW', 'Allemagne', 1916),
('Mercedes-Benz', 'Allemagne', 1926),
('Audi', 'Allemagne', 1909),
('Volkswagen', 'Allemagne', 1937),
('Toyota', 'Japon', 1937),
('Honda', 'Japon', 1948),
('Ford', 'États-Unis', 1903),
('Renault', 'France', 1899),
('Peugeot', 'France', 1810),
('Citroën', 'France', 1919),
('Tesla', 'États-Unis', 2003),
('Hyundai', 'Corée du Sud', 1967),
('Kia', 'Corée du Sud', 1944),
('Nissan', 'Japon', 1933),
('Mazda', 'Japon', 1920),
('Volvo', 'Suède', 1927),
('Fiat', 'Italie', 1899),
('Opel', 'Allemagne', 1862),
('Skoda', 'République Tchèque', 1895),
('Seat', 'Espagne', 1950)
ON CONFLICT (name) DO NOTHING;

-- Insertion des modèles principaux
INSERT INTO car_models (brand_id, name, generation, vehicle_type, fuel_type) VALUES
-- BMW
(1, 'Série 1', 'F40', 'compact', 'essence'),
(1, 'Série 3', 'G20', 'berline', 'essence'),
(1, 'Série 5', 'G30', 'berline', 'diesel'),
(1, 'Série 7', 'G70', 'berline luxe', 'hybride'),
(1, 'X1', 'U11', 'suv compact', 'essence'),
(1, 'X3', 'G01', 'suv', 'diesel'),
(1, 'X5', 'G05', 'suv', 'hybride'),

-- Mercedes
(2, 'Classe A', 'W177', 'compact', 'essence'),
(2, 'Classe C', 'W206', 'berline', 'diesel'),
(2, 'Classe E', 'W214', 'berline', 'hybride'),
(2, 'Classe S', 'W223', 'berline luxe', 'essence'),
(2, 'GLA', 'H247', 'suv compact', 'essence'),
(2, 'GLC', 'X254', 'suv', 'diesel'),
(2, 'GLE', 'W167', 'suv', 'hybride'),

-- Audi
(3, 'A1', 'GB', 'compact', 'essence'),
(3, 'A3', '8Y', 'berline compacte', 'essence'),
(3, 'A4', 'B9', 'berline', 'diesel'),
(3, 'A6', 'C8', 'berline', 'hybride'),
(3, 'Q2', 'GA', 'suv compact', 'essence'),
(3, 'Q3', 'F3', 'suv', 'diesel'),
(3, 'Q5', 'FY', 'suv', 'hybride'),

-- Toyota
(5, 'Yaris', 'XP210', 'compact', 'hybride'),
(5, 'Corolla', 'E210', 'berline', 'hybride'),
(5, 'Camry', 'XV70', 'berline', 'hybride'),
(5, 'RAV4', 'XA50', 'suv', 'hybride'),
(5, 'C-HR', 'AX10', 'suv compact', 'hybride'),

-- Renault
(8, 'Clio', '5', 'compact', 'essence'),
(8, 'Megane', '4', 'berline', 'diesel'),
(8, 'Captur', '2', 'suv compact', 'essence'),
(8, 'Kadjar', '1', 'suv', 'diesel'),

-- Peugeot
(9, '208', '2', 'compact', 'essence'),
(9, '308', '2', 'berline', 'diesel'),
(9, '508', '2', 'berline', 'hybride'),
(9, '2008', '2', 'suv compact', 'essence'),
(9, '3008', '2', 'suv', 'diesel')
ON CONFLICT (brand_id, name, generation) DO NOTHING;

-- =============================================
-- VUES POUR FACILITER LES REQUÊTES
-- =============================================

-- Vue pour les détections complètes avec marque/modèle
CREATE OR REPLACE VIEW v_detections_complete AS
SELECT 
    d.id,
    d.original_filename,
    d.created_at,
    dd.bbox_confidence,
    dd.brand_confidence,
    dd.model_confidence,
    cb.name as brand_name,
    cm.name as model_name,
    cm.generation as model_generation,
    u.username
FROM detections d
LEFT JOIN detection_details dd ON d.id = dd.detection_id
LEFT JOIN car_brands cb ON dd.brand_id = cb.id
LEFT JOIN car_models cm ON dd.model_id = cm.id
LEFT JOIN users u ON d.user_id = u.id;

-- Vue pour les statistiques des marques
CREATE OR REPLACE VIEW v_brand_statistics AS
SELECT 
    cb.name as brand_name,
    COUNT(*) as detection_count,
    AVG(dd.brand_confidence) as avg_confidence,
    MAX(dd.brand_confidence) as max_confidence,
    MIN(dd.brand_confidence) as min_confidence
FROM detection_details dd
JOIN car_brands cb ON dd.brand_id = cb.id
GROUP BY cb.name
ORDER BY detection_count DESC;

-- Vue pour l'activité utilisateur
CREATE OR REPLACE VIEW v_user_activity AS
SELECT 
    u.username,
    u.email,
    COUNT(DISTINCT d.id) as detection_count,
    COUNT(DISTINCT ch.id) as chat_message_count,
    MAX(d.created_at) as last_detection,
    MAX(ch.created_at) as last_chat
FROM users u
LEFT JOIN detections d ON u.id = d.user_id
LEFT JOIN chat_history ch ON u.id = ch.user_id
GROUP BY u.id, u.username, u.email;

-- =============================================
-- FONCTIONS UTILES
-- =============================================

-- Fonction pour calculer les statistiques quotidiennes
CREATE OR REPLACE FUNCTION get_daily_stats(date_param DATE)
RETURNS TABLE(
    total_detections BIGINT,
    total_chats BIGINT,
    avg_confidence NUMERIC,
    unique_users BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(DISTINCT d.id) as total_detections,
        COUNT(DISTINCT ch.id) as total_chats,
        ROUND(AVG(COALESCE(d.avg_confidence, 0))::NUMERIC, 3) as avg_confidence,
        COUNT(DISTINCT COALESCE(d.user_id, ch.user_id)) as unique_users
    FROM 
        (SELECT 1) as dummy
    LEFT JOIN detections d ON DATE(d.created_at) = date_param
    LEFT JOIN chat_history ch ON DATE(ch.created_at) = date_param;
END;
$$ LANGUAGE plpgsql;

-- =============================================
-- TRIGGERS POUR MAINTENANCE AUTOMATIQUE
-- =============================================

-- Trigger pour mettre à jour updated_at automatiquement
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Application du trigger aux tables concernées
DROP TRIGGER IF EXISTS update_users_updated_at ON users;
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_user_feedback_updated_at ON user_feedback;
CREATE TRIGGER update_user_feedback_updated_at BEFORE UPDATE ON user_feedback
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =============================================
-- COMMENTAIRES POUR LA DOCUMENTATION
-- =============================================

COMMENT ON TABLE detections IS 'Stocke les métadonnées des analyses d''images';
COMMENT ON TABLE detection_details IS 'Détails des voitures détectées dans chaque analyse';
COMMENT ON TABLE chat_history IS 'Historique complet des conversations avec le chatbot';
COMMENT ON TABLE car_brands IS 'Référentiel des marques de voitures reconnues';
COMMENT ON TABLE car_models IS 'Référentiel des modèles de voitures avec leurs générations';

COMMENT ON COLUMN detections.processing_time IS 'Temps total de traitement en secondes';
COMMENT ON COLUMN detection_details.bbox_confidence IS 'Confiance de la détection YOLO (0-1)';
COMMENT ON COLUMN detection_details.brand_confidence IS 'Confiance de la classification marque (0-1)';

-- =============================================
-- FIN DU SCRIPT
-- =============================================






    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Application du trigger aux tables concernées
DROP TRIGGER IF EXISTS update_users_updated_at ON users;
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_user_feedback_updated_at ON user_feedback;
CREATE TRIGGER update_user_feedback_updated_at BEFORE UPDATE ON user_feedback
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =============================================
-- COMMENTAIRES POUR LA DOCUMENTATION
-- =============================================

COMMENT ON TABLE detections IS 'Stocke les métadonnées des analyses d''images';
COMMENT ON TABLE detection_details IS 'Détails des voitures détectées dans chaque analyse';
COMMENT ON TABLE chat_history IS 'Historique complet des conversations avec le chatbot';
COMMENT ON TABLE car_brands IS 'Référentiel des marques de voitures reconnues';
COMMENT ON TABLE car_models IS 'Référentiel des modèles de voitures avec leurs générations';

COMMENT ON COLUMN detections.processing_time IS 'Temps total de traitement en secondes';
COMMENT ON COLUMN detection_details.bbox_confidence IS 'Confiance de la détection YOLO (0-1)';
COMMENT ON COLUMN detection_details.brand_confidence IS 'Confiance de la classification marque (0-1)';

-- =============================================
-- FIN DU SCRIPT
-- =============================================






    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Application du trigger aux tables concernées
DROP TRIGGER IF EXISTS update_users_updated_at ON users;
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_user_feedback_updated_at ON user_feedback;
CREATE TRIGGER update_user_feedback_updated_at BEFORE UPDATE ON user_feedback
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =============================================
-- COMMENTAIRES POUR LA DOCUMENTATION
-- =============================================

COMMENT ON TABLE detections IS 'Stocke les métadonnées des analyses d''images';
COMMENT ON TABLE detection_details IS 'Détails des voitures détectées dans chaque analyse';
COMMENT ON TABLE chat_history IS 'Historique complet des conversations avec le chatbot';
COMMENT ON TABLE car_brands IS 'Référentiel des marques de voitures reconnues';
COMMENT ON TABLE car_models IS 'Référentiel des modèles de voitures avec leurs générations';

COMMENT ON COLUMN detections.processing_time IS 'Temps total de traitement en secondes';
COMMENT ON COLUMN detection_details.bbox_confidence IS 'Confiance de la détection YOLO (0-1)';
COMMENT ON COLUMN detection_details.brand_confidence IS 'Confiance de la classification marque (0-1)';

-- =============================================
-- FIN DU SCRIPT
-- =============================================





