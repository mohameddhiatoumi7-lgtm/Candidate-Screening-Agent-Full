"""
=========================================================
TRAITEMENT BATCH DES OFFRES D'EMPLOI → CORPUS EMBEDDING
=========================================================

Ce script :
- charge un fichier JSON contenant plusieurs offres d'emploi,
- exécute JobEmbeddingAgent sur chaque offre,
- génère un fichier de sortie ne contenant que les corpus embedding_ready_corpus,
- sauvegarde automatiquement toutes les 100 offres pour éviter les pertes.
"""

import json
import os
import time
from tqdm import tqdm
from job_embedding_agent import JobEmbeddingAgent  # ⚠️ importe le fichier précédent


# ==============================
# CONFIGURATION UTILISATEUR
# ==============================

INPUT_FILE = "data/job_offers_full.json"       # ton fichier d’entrée (liste de 4011 offres)
OUTPUT_FILE = "data/job_offers_corpus.json"    # fichier de sortie à créer
SAVE_EVERY = 100                               # sauvegarde toutes les 100 offres
SLEEP_BETWEEN = 1.5                            # pause légère entre chaque appel API (évite throttling)


# ==============================
# FONCTION PRINCIPALE
# ==============================

def process_jobs_in_batch():
    # Charger les offres
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        job_offers = json.load(f)

    # Charger résultats existants si on relance après un crash
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            existing_results = json.load(f)
    else:
        existing_results = []

    processed_ids = {job["job_id"] for job in existing_results if "job_id" in job}

    print(f"🔍 {len(existing_results)} offres déjà traitées. {len(job_offers) - len(existing_results)} restantes.\n")

    agent = JobEmbeddingAgent()
    results = existing_results

    for i, job in enumerate(tqdm(job_offers, desc="Traitement des offres")):
        job_id = job.get("id", f"job_{i}")

        # Ignorer si déjà traité
        if job_id in processed_ids:
            continue

        try:
            result = agent.process_job_json(job)
            results.append(result)
            processed_ids.add(job_id)
        except Exception as e:
            print(f"⚠️ Erreur sur job {job_id}: {e}")
            continue

        # Sauvegarde toutes les X offres
        if len(results) % SAVE_EVERY == 0:
            with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
                json.dump(results, out, ensure_ascii=False, indent=2)
            print(f"💾 Sauvegardé {len(results)} offres traitées jusqu’ici.")
            time.sleep(2)

        # Pause légère entre appels
        time.sleep(SLEEP_BETWEEN)

    # Sauvegarde finale
    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        json.dump(results, out, ensure_ascii=False, indent=2)

    print(f"\n✅ Traitement terminé : {len(results)} offres enregistrées dans {OUTPUT_FILE}")


# ==============================
# EXÉCUTION DIRECTE
# ==============================

if __name__ == "__main__":
    process_jobs_in_batch()
