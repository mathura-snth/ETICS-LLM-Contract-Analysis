import re
import sys
import fitz  # PyMuPDF

# Un titre d'article = un numéro suivi d'un point, ex: "2." ou "2.3.1 "
TITRE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+\S")


def extract_clauses(pdf_path):
    clauses = [{"article": "preambule", "page_debut": 1, "page_fin": 1, "texte": ""}]

    doc = fitz.open(pdf_path)
    for num_page, page in enumerate(doc, start=1):
        for ligne in page.get_text().split("\n"):
            ligne = ligne.strip()

            # on saute les lignes vides, les numéros de page seuls
            # et les lignes du sommaire (qui contiennent des "......")
            if ligne == "" or ligne.isdigit() or "...." in ligne:
                continue

            match = TITRE.match(ligne)
            if match:
                # nouvelle clause
                clauses.append({
                    "article": match.group(1),
                    "page_debut": num_page,
                    "page_fin": num_page,
                    "texte": ligne,
                })
            else:
                # on ajoute la ligne à la clause en cours
                clauses[-1]["texte"] += " " + ligne
                clauses[-1]["page_fin"] = num_page

    return clauses


if __name__ == "__main__":
    resultat = extract_clauses(sys.argv[1])
    print(len(resultat), "clauses extraites")
    for c in resultat[:5]:
        print(c["article"], f"p.{c['page_debut']}-{c['page_fin']}", c["texte"][:80])