# Commit 3: Implémentation du Classifieur LLM et LLM-as-a-Judge
# Utilise un LLM pour détecter la toxicité avec contrôle d'ancrage (groundedness)

import json

# Simulation d'une API LLM (ex: OpenAI, Anthropic, Mistral)
def call_llm_api(prompt):
    """Fonction mockée pour l'entretien. Dans la réalité, on appelle l'API ici."""
    # Simulation d'une réponse JSON pour l'article 10 (Modification unilatérale)
    return """
    {
        "is_toxic": true,
        "categorie": "Consentement libre",
        "niveau": 3,
        "justification": "La clause impose une modification réputée acceptée par le silence du client sous 2 mois, créant un déséquilibre majeur.",
        "citations_ancrage": ["réputée acceptée en l'absence de contestation écrite sous 2 mois"]
    }
    """

def classify_clause(clause_text):
    """
    Agent 1 : Classifieur de toxicité avec obligation de fournir des citations (Groundedness).
    """
    prompt = f"""
    En tant qu'expert juridique en protection des consommateurs, évalue cette clause bancaire.
    Critères : équilibre entre les parties, transparence, justice/équité, données personnelles.
    
    Clause : "{clause_text}"
    
    Réponds OBLIGATOIREMENT au format JSON avec les clés :
    - is_toxic (booléen)
    - categorie (string)
    - niveau (entier de 0 à 3)
    - justification (string)
    - citations_ancrage (liste de strings exacts tirés de la clause prouvant la toxicité)
    """
    response = call_llm_api(prompt)
    return json.loads(response)

def llm_as_a_judge(clause_text, justification, citations):
    """
    Agent 2 : LLM-as-a-Judge pour évaluer qualitativement l'Agent 1.
    Contrôle d'ancrage (Groundedness check).
    """
    prompt = f"""
    Évalue l'analyse suivante d'une clause bancaire.
    Clause originale : {clause_text}
    Justification de l'IA : {justification}
    Citations fournies : {citations}
    
    Tâche 1: Vérifie si les citations sont EXACTEMENT présentes dans le texte (Groundedness).
    Tâche 2: Note de 1 à 5 si la justification démontre bien un problème éthique.
    
    Réponds en JSON avec les clés 'groundedness_pass' (bool) et 'score_qualite' (int).
    """
    # Mock response
    return {"groundedness_pass": True, "score_qualite": 4}

if __name__ == "__main__":
    sample_clause = "Toute modification est réputée acceptée en l'absence de contestation écrite sous 2 mois."
    
    print("--- Étape 1 : Classification LLM ---")
    classification = classify_clause(sample_clause)
    print(json.dumps(classification, indent=2, ensure_ascii=False))
    
    print("\n--- Étape 2 : LLM-as-a-Judge (Contrôle d'ancrage) ---")
    evaluation = llm_as_a_judge(sample_clause, classification["justification"], classification["citations_ancrage"])
    print(json.dumps(evaluation, indent=2, ensure_ascii=False))