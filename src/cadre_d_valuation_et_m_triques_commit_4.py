# Commit 4: Cadre d'évaluation du classifieur par rapport au Golden Dataset
# Calcul de la matrice de confusion, Précision, Rappel et F1-Score (Priorité Rappel)

from sklearn.metrics import confusion_matrix, classification_report, fbeta_score
import numpy as np

def evaluate_model_performance(y_true, y_pred):
    """
    Compare les prédictions du LLM avec le Golden Dataset (annoté manuellement).
    Dans le cadre "Data for Ethics", nous privilégions le Rappel (ne pas rater une clause abusive).
    """
    # 1 = Toxique (Abusive), 0 = Non toxique
    
    # 1. Matrice de confusion
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    print("=== MATRICE DE CONFUSION ===")
    print(f"Vrais Positifs (Toxique correctement détecté) : {tp}")
    print(f"Faux Négatifs (Toxique raté - DANGER)         : {fn}")
    print(f"Faux Positifs (Fausse alerte)                 : {fp}")
    print(f"Vrais Négatifs (Sain correctement détecté)    : {tn}\n")
    
    # 2. Rapport de classification (Précision, Rappel, F1)
    print("=== RAPPORT DE CLASSIFICATION ===")
    print(classification_report(y_true, y_pred, target_names=["Safe", "Toxique"]))
    
    # 3. F-beta score avec beta=2 pour donner la priorité au RAPPEL
    # Un F2-score élevé signifie qu'on minimise les faux négatifs.
    f2 = fbeta_score(y_true, y_pred, beta=2)
    print("=== MÉTRIQUE SPÉCIFIQUE ETICS ===")
    print(f"F2-Score (Priorité au Rappel) : {f2:.2f}")
    
if __name__ == "__main__":
    # Simulation d'un Golden Dataset de 10 clauses (annoté par les étudiants)
    golden_dataset_labels = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0]
    
    # Simulation des prédictions de notre LLM (il rate une clause toxique, et fait une fausse alerte)
    llm_predictions       = [1, 0, 1, 0, 0, 1, 1, 0, 1, 0]
    
    evaluate_model_performance(golden_dataset_labels, llm_predictions)