from flask import Flask, render_template, request, send_file
import os
from werkzeug.utils import secure_filename
from docx import Document
from reportlab.pdfgen import canvas

app = Flask(__name__)

UPLOAD_FOLDER = r"C:\Users\tasni\OneDrive\Documents\Docx2pdf\uploaded"
CONVERTED_FOLDER = r"C:\Users\tasni\OneDrive\Documents\Docx2pdf\converted"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CONVERTED_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

def docx_to_pdf(docx_path, pdf_path):
    # Read DOCX file
    doc = Document(docx_path)

    # Create PDF
    pdf = canvas.Canvas(pdf_path)
    pdf.setFont("Helvetica", 12)
    y = 800  # starting position

    for para in doc.paragraphs:
        text = para.text
        if text.strip():  # skip empty lines
            pdf.drawString(50, y, text)
            y -= 20
            if y < 50:  # new page if near bottom
                pdf.showPage()
                pdf.setFont("Helvetica", 12)
                y = 800

    pdf.save()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "file" not in request.files:
            return "No file uploaded", 400
        file = request.files["file"]

        if file.filename == "":
            return "No file selected", 400
        
        if file and file.filename.endswith(".docx"):
            filename = secure_filename(file.filename)
            docx_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(docx_path)

            pdf_filename = filename.rsplit(".", 1)[0] + ".pdf"
            pdf_path = os.path.join(CONVERTED_FOLDER, pdf_filename)

            docx_to_pdf(docx_path, pdf_path)

            return send_file(pdf_path, as_attachment=True)

        return "Only .docx files allowed", 400

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
