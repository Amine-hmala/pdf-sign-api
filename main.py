from fastapi import FastAPI, UploadFile, File
import fitz
import uuid
import os

app = FastAPI()

@app.post("/sign")
async def sign_pdf(
    pdf: UploadFile = File(...),
    signature: UploadFile = File(...)
):
    pdf_path = f"/tmp/{uuid.uuid4()}.pdf"
    sig_path = f"/tmp/{uuid.uuid4()}.png"
    out_path = pdf_path.replace(".pdf", "_signed.pdf")

    with open(pdf_path, "wb") as f:
        f.write(await pdf.read())

    with open(sig_path, "wb") as f:
        f.write(await signature.read())

    doc = fitz.open(pdf_path)
    page = doc[-1]

    img_doc = fitz.open(sig_path)
    img = fitz.Pixmap(fitz.csRGB, img_doc)

    largeur = 200
    ratio = largeur / img.width
    hauteur = img.height * ratio

    rect = fitz.Rect(
        page.rect.width - largeur - 50,
        page.rect.height - hauteur - 50,
        page.rect.width - 50,
        page.rect.height - 50
    )

    page.insert_image(rect, pixmap=img)
    doc.save(out_path)
    doc.close()

    return {"status": "ok"}
