import pdfplumber

def extract_resume_text(file):

    text = ""

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text()
    
    return text
# print(extract_resume_text(r"C:\Users\venuk\Desktop\Ml\job_recommender_system\Venu_Kondaveti_Resume.pdf"))