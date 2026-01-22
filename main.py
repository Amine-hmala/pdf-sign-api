from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import fitz
import uuid
import os

app = FastAPI()

@app.get("/")
def root():
    return {"message": "API PDF-Signature active ! Utilisez POST /sign pour signer vos PDFs."}

@app.post("/sign")
async def sign_pdf(
    pdf: UploadFile = File(...),
    signature: UploadFile = File(...)
):
    # Génération de chemins temporaires uniques
    pdf_path = f"/tmp/{uuid.uuid4()}.pdf"
    sig_path = f"/tmp/{uuid.uuid4()}.pdf"       # maintenant c'est un PDF
    out_path = pdf_path.replace(".pdf", "_signed.pdf")

    # Sauvegarde des fichiers reçus
    with open(pdf_path, "wb") as f:
        f.write(await pdf.read())
    with open(sig_path, "wb") as f:
        f.write(await signature.read())

    # Ouvrir le PDF principal et la dernière page
    doc = fitz.open(pdf_path)
    page = doc[-1]

    # Ouvrir le PDF de signature et convertir la première page en pixmap
    sig_doc = fitz.open(sig_path)
    sig_page = sig_doc[0]  # première page du PDF de signature
    img = sig_page.get_pixmap()  # conversion en image

    # Paramètres de placement (bas-droite)
    largeur = 300
    ratio = largeur / img.width
    hauteur = img.height * ratio

    rect = fitz.Rect(
        page.rect.width - largeur - 50,      # marge droite
        page.rect.height - hauteur - 50,     # marge bas
        page.rect.width - 50,
        page.rect.height - 50
    )

    # Insérer la signature
    page.insert_image(rect, pixmap=img)

    # Sauvegarder le PDF signé
    doc.save(out_path)
    doc.close()
    sig_doc.close()

    # Retourner le PDF signé
    return FileResponse(out_path, filename="document_signe.pdf", media_type="application/pdf")
