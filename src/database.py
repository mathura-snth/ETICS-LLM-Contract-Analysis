import hashlib
import os
import sys

import fitz
import psycopg2

from extraction import extract_clauses


def connexion():
    # mêmes valeurs que .env.example (le conteneur écoute sur localhost:5432)
    return psycopg2.connect(
        host="localhost",
        port=5432,
        dbname=os.getenv("POSTGRES_DB", "etics_db"),
        user=os.getenv("POSTGRES_USER", "etics"),
        password=os.getenv("POSTGRES_PASSWORD", "changeme"),
    )


def importer(pdf_path, organisation, type_contrat):
    nom_fichier = os.path.basename(pdf_path)

    # empreinte du fichier : sert à ne pas importer deux fois le même PDF
    with open(pdf_path, "rb") as f:
        hash_pdf = hashlib.sha256(f.read()).hexdigest()

    clauses = extract_clauses(pdf_path)
    nb_pages = fitz.open(pdf_path).page_count

    conn = connexion()
    with conn, conn.cursor() as cur:  # "with conn" : commit si tout va bien, rollback sinon
        cur.execute("SELECT id_doc FROM document WHERE hash_sha256 = %s", (hash_pdf,))
        if cur.fetchone():
            print("Ce PDF est déjà importé.")
            conn.close()
            return

        # 1. l'organisation (créée si elle n'existe pas)
        cur.execute(
            "INSERT INTO organisation (nom) VALUES (%s) "
            "ON CONFLICT (nom) DO UPDATE SET nom = EXCLUDED.nom RETURNING id_org",
            (organisation,),
        )
        id_org = cur.fetchone()[0]

        # 2. le document
        cur.execute(
            "INSERT INTO document (id_org, type_contrat, titre, nom_fichier, nb_pages, hash_sha256) "
            "VALUES (%s, %s, %s, %s, %s, %s) RETURNING id_doc",
            (id_org, type_contrat, nom_fichier, nom_fichier, nb_pages, hash_pdf),
        )
        id_doc = cur.fetchone()[0]

        # 3. les clauses
        for ordre, c in enumerate(clauses, start=1):
            cur.execute(
                "INSERT INTO clause (id_doc, ordre, article, page_debut, page_fin, texte) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (id_doc, ordre, c["article"], c["page_debut"], c["page_fin"], c["texte"]),
            )

    conn.close()
    print(f"{len(clauses)} clauses importées (document {id_doc}).")


if __name__ == "__main__":
    # python3 src/database.py pdfs/2024_conditions_generales_part.pdf "Crédit Mutuel" convention_compte
    importer(sys.argv[1], sys.argv[2], sys.argv[3])