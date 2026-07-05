from flask import Flask, render_template, request
import pdfplumber
import os
import re

app = Flask(__name__)

# Upload folder
UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def extract_details(text):
    # Name (Assume first line is name)
    lines = text.split("\n")
    name = lines[0].strip() if lines else ""

    # Email
    email = ""
    email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    if email_match:
        email = email_match.group()

    # Phone
    phone = ""
    phone_match = re.search(r'(\+91[- ]?)?[6-9]\d{9}', text)
    if phone_match:
        phone = phone_match.group()

    # Skills
    skills_list = [
        "Python",
        "Flask",
        "HTML",
        "CSS",
        "Java",
        "C++",
        "JavaScript",
        "SQL",
        "Git",
        "GitHub",
        "Machine Learning",
        "Data Science"
    ]

    skills = []

    for skill in skills_list:
        if skill.lower() in text.lower():
            skills.append(skill)

    return name, email, phone, skills


@app.route("/", methods=["GET", "POST"])
def home():

    text = ""
    name = ""
    email = ""
    phone = ""
    skills = []

    if request.method == "POST":

        if "resume" not in request.files:
            return "No file selected."

        file = request.files["resume"]

        if file.filename == "":
            return "Please select a PDF."

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        try:
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

            name, email, phone, skills = extract_details(text)

        except Exception as e:
            text = f"Error reading PDF: {e}"

    return render_template(
        "index.html",
        text=text,
        name=name,
        email=email,
        phone=phone,
        skills=skills
    )


if __name__ == "__main__":
    app.run(debug=True)