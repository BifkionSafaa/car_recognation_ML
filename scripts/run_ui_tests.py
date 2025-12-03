"""
Script pour exécuter tous les tests d'interface utilisateur
"""
import sys
from pathlib import Path
import subprocess

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def run_ui_tests():
    """Exécute tous les tests UI"""
    print("="*60)
    print("🧪 EXÉCUTION DES TESTS D'INTERFACE UTILISATEUR")
    print("="*60)
    print()
    
    test_files = [
        "tests/test_ui_detection.py",
        "tests/test_ui_chatbot.py",
        "tests/test_ui_dashboard.py",
        "tests/test_ui_components.py",
        "tests/test_ui_navigation.py",
        "tests/test_ui_usability.py",
        "tests/test_components.py",  # Tests existants
    ]
    
    results = {}
    
    for test_file in test_files:
        test_path = project_root / test_file
        if not test_path.exists():
            print(f"⚠️  {test_file} not found, skipping...")
            continue
        
        print(f"\n{'='*60}")
        print(f"📋 Running: {test_file}")
        print(f"{'='*60}\n")
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(test_path), "-v"],
                cwd=str(project_root),
                capture_output=True,
                text=True
            )
            
            results[test_file] = {
                "success": result.returncode == 0,
                "output": result.stdout,
                "errors": result.stderr
            }
            
            if result.returncode == 0:
                print(f"✅ {test_file} passed")
            else:
                print(f"❌ {test_file} failed")
                print(result.stdout)
                if result.stderr:
                    print(result.stderr)
        except Exception as e:
            print(f"❌ Error running {test_file}: {e}")
            results[test_file] = {
                "success": False,
                "error": str(e)
            }
    
    # Summary
    print("\n" + "="*60)
    print("📊 RÉSUMÉ DES TESTS UI")
    print("="*60)
    
    passed = sum(1 for r in results.values() if r.get("success", False))
    total = len(results)
    
    for test_file, result in results.items():
        status = "✅ PASS" if result.get("success", False) else "❌ FAIL"
        print(f"{status} - {test_file}")
    
    print(f"\n✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 Tous les tests UI sont passés !")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) ont échoué")
        return 1


if __name__ == "__main__":
    exit_code = run_ui_tests()
    sys.exit(exit_code)



