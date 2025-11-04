"use client";

import React, { useState } from "react";

type MatchResult = {
  cv_id: string;
  job_id: string;
  similarity_score: number;
  llm_explanation: string;
  llm_score: number;
  final_score: number;
};

export default function MatchingPage() {
  const [cvId, setCvId] = useState("");
  const [matches, setMatches] = useState<MatchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleMatch = async () => {
    if (!cvId.trim()) {
      setError("Veuillez entrer un CV ID.");
      return;
    }

    setLoading(true);
    setError(null);
    setMatches([]);

    try {
      console.log("🔍 Envoi du CV ID:", cvId);

      // ✅ Correction : l'ID doit être dans le chemin (pas en query string)
      const res = await fetch(`https://leota-unmasticated-undilatorily.ngrok-free.dev/app2/api/match/${encodeURIComponent(cvId)}`, {
        method: "GET",
        headers: { "Content-Type": "application/json" },
      });

      if (!res.ok) {
        const errText = await res.text();
        throw new Error(`Erreur API (${res.status}) : ${errText}`);
      }

      const data = await res.json();

      if (!Array.isArray(data)) {
        throw new Error("Réponse invalide : tableau attendu.");
      }

      setMatches(data.slice(0, 5)); // top 5 offres
    } catch (err: any) {
      console.error("❌ Erreur API matching :", err);
      setError(err.message || "Erreur inattendue lors du matching.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-8 max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold mb-6 text-gray-800">🔗 Matching CV ↔ Offres</h1>

      <div className="flex gap-3 mb-6">
        <input
          type="text"
          placeholder="Entrez un CV ID (ex: 68fe0da7b415e5af9c8e3a73)"
          value={cvId}
          onChange={(e) => setCvId(e.target.value)}
          className="flex-grow border rounded-lg px-4 py-2 focus:ring-2 focus:ring-blue-500 outline-none"
        />
        <button
          onClick={handleMatch}
          disabled={loading}
          className="bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-lg transition-all"
        >
          {loading ? "Analyse..." : "Lancer le matching"}
        </button>
      </div>

      {error && <p className="text-red-600 mb-4 font-medium">❌ {error}</p>}

      {matches.length > 0 && (
        <div className="mt-6 space-y-6">
          {matches.map((m, idx) => (
            <div
              key={idx}
              className="border rounded-lg shadow-sm p-4 bg-white hover:shadow-md transition-all"
            >
              <div className="flex justify-between items-center mb-2">
                <h2 className="font-bold text-lg text-gray-800">
                  Offre #{idx + 1} — ID : {m.job_id}
                </h2>
                <span className="text-sm bg-blue-100 text-blue-800 px-3 py-1 rounded-full">
                  Score final : {(m.final_score * 100).toFixed(1)}%
                </span>
              </div>

              <p className="text-gray-600 text-sm mb-2">
                Similarité : {(m.similarity_score * 100).toFixed(1)}% | Score LLM : {m.llm_score}
              </p>

              <details className="bg-gray-50 rounded-lg p-3 text-sm text-gray-700">
                <summary className="cursor-pointer font-medium text-blue-700 mb-2">
                  Explication du LLM
                </summary>
                <p className="whitespace-pre-line mt-2">{m.llm_explanation}</p>
              </details>
            </div>
          ))}
        </div>
      )}

      {!loading && matches.length === 0 && !error && (
        <p className="text-gray-500 text-center mt-10">
          🔍 Entrez un CV ID et lancez le matching pour voir les résultats.
        </p>
      )}
    </div>
  );
}
