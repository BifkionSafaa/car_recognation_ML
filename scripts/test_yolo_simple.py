"""
Script simple pour tester YOLO avec une image
Usage: python scripts/test_yolo_simple.py [chemin_image]
"""
import sys
from pathlib import Path
import cv2

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.yolo_engine import YOLOEngine

def main():
    print("=" * 60)
    print("TEST YOLO - DÉTECTION DE VOITURES")
    print("=" * 60)
    
    # 1. Vérifier si une image est fournie
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        print("\n❌ Erreur: Aucune image fournie")
        print("\nUsage:")
        print("  python scripts/test_yolo_simple.py chemin/vers/image.jpg")
        print("\nExemples:")
        print("  python scripts/test_yolo_simple.py data/yolo_test_result.jpg")
        print("  python scripts/test_yolo_simple.py C:/Users/MonNom/Desktop/ma_voiture.jpg")
        print("\n💡 Astuce: Tu peux aussi utiliser le script automatique:")
        print("  python scripts/test_yolo_real.py")
        return
    
    # 2. Vérifier que l'image existe
    if not Path(image_path).exists():
        print(f"\n❌ Erreur: L'image n'existe pas: {image_path}")
        return
    
    # 3. Initialiser YOLO
    print("\n1. Initialisation YOLO...")
    yolo = YOLOEngine()
    
    if yolo.use_simulation:
        print("   ⚠️  Mode SIMULATION (ultralytics non installé)")
        print("   Installez avec: pip install ultralytics")
    else:
        print("   ✅ YOLOv8 chargé")
    
    # 4. Charger l'image
    print(f"\n2. Chargement de l'image: {image_path}")
    image_bgr = cv2.imread(image_path)
    
    if image_bgr is None:
        print("   ❌ Impossible de charger l'image")
        return
    
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    print(f"   ✅ Image chargée: {image_rgb.shape[1]}x{image_rgb.shape[0]} pixels")
    
    # 5. Détection
    print("\n3. Détection en cours...")
    detections = yolo.detect_cars(image_rgb)
    
    print(f"\n✅ Résultat: {len(detections)} véhicule(s) détecté(s)")
    
    if len(detections) > 0:
        print("\nDétails:")
        for i, det in enumerate(detections, 1):
            x1, y1, x2, y2 = det["box"]
            print(f"\n  Véhicule {i}:")
            print(f"  - Type: {det['class']}")
            print(f"  - Confiance: {det['confidence']:.1%}")
            print(f"  - Position: ({x1}, {y1}) → ({x2}, {y2})")
        
        # 6. Sauvegarder résultat
        result_image = yolo.draw_detections(image_rgb, detections)
        output_path = PROJECT_ROOT / "data" / "resultat_detection.jpg"
        cv2.imwrite(str(output_path), cv2.cvtColor(result_image, cv2.COLOR_RGB2BGR))
        print(f"\n💾 Image avec détections sauvegardée: {output_path}")
    else:
        print("\n⚠️  Aucun véhicule détecté dans l'image")
        print("   Essayez avec une autre image contenant des voitures")

if __name__ == "__main__":
    main()






