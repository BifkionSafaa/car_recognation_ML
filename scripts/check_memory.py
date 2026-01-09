#!/usr/bin/env python3
"""Vérifier l'utilisation de la RAM et du disque"""
import psutil
import os

print("="*70)
print("📊 ÉTAT DU SYSTÈME")
print("="*70)

# RAM
mem = psutil.virtual_memory()
print(f"\n💾 RAM:")
print(f"   - Total: {mem.total / (1024**3):.2f} GB")
print(f"   - Utilisé: {mem.used / (1024**3):.2f} GB ({mem.percent:.1f}%)")
print(f"   - Disponible: {mem.available / (1024**3):.2f} GB")

if mem.percent > 90:
    status = "❌ CRITIQUE - Fermez des applications!"
elif mem.percent > 80:
    status = "⚠️ ÉLEVÉ - Risque d'erreurs"
else:
    status = "✅ OK"

print(f"   - Status: {status}")

# Disque
disk = psutil.disk_usage('C:\\')
print(f"\n💿 DISQUE (C:\\):")
print(f"   - Total: {disk.total / (1024**3):.2f} GB")
print(f"   - Utilisé: {disk.used / (1024**3):.2f} GB ({disk.percent:.1f}%)")
print(f"   - Libre: {disk.free / (1024**3):.2f} GB")

if disk.percent > 90:
    disk_status = "❌ CRITIQUE - Nettoyez le disque!"
elif disk.percent > 80:
    disk_status = "⚠️ ÉLEVÉ"
else:
    disk_status = "✅ OK"

print(f"   - Status: {disk_status}")

# Processus qui consomment le plus de RAM
print(f"\n🔍 TOP 5 PROCESSUS (RAM):")
processes = []
for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
    try:
        processes.append((proc.info['name'], proc.info['memory_info'].rss / (1024**3)))
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass

processes.sort(key=lambda x: x[1], reverse=True)
for name, mem_gb in processes[:5]:
    print(f"   - {name}: {mem_gb:.2f} GB")

print("\n" + "="*70)
print("💡 RECOMMANDATIONS:")
if mem.percent > 80:
    print("   ⚠️ RAM saturée - C'est probablement la cause de l'erreur MKL!")
    print("   → Fermez les applications inutiles (Java IDE, navigateurs, etc.)")
    print("   → Réduisez le batch size à 2 dans le notebook")
    print("   → Réduisez l'input size à (224, 224) dans le notebook")
else:
    print("   ✅ RAM suffisante, le problème MKL est probablement dû aux threads")
    print("   → La correction MKL devrait résoudre le problème")
print("="*70)





