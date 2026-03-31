import pdfplumber
from transformers import AutoTokenizer, AutoModelForTokenClassification
import torch
import re

MODEL_NAME = "yashpwr/resume-ner-bert-v2"

# ---- Step 1: Load model ----
print("Loading model...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForTokenClassification.from_pretrained(MODEL_NAME)
print("Model loaded!")
print("Labels:", model.config.id2label)

# ---- Step 2: Read your PDF ----
PDF_PATH = r"C:\Users\venuk\Desktop\Ml\job_recommender_system\Venu_Kondaveti_Resume.pdf"  # your path

with pdfplumber.open(PDF_PATH) as pdf:
    text = ""
    for page in pdf.pages:
        text += page.extract_text()

print("\n=== RAW RESUME TEXT (first 500 chars) ===")
print(text[:500])

# ---- Step 3: Preprocess ----
text = text[:2000]
text = text.replace(",", "\n")
text = re.sub(r"\s+", " ", text)

print("\n=== PREPROCESSED TEXT ===")
print(text[:500])

# ---- Step 4: Tokenize & Predict ----
inputs = tokenizer(
    text,
    return_tensors="pt",
    truncation=True,
    max_length=512,
    padding=True
)

with torch.no_grad():
    outputs = model(**inputs)
    predictions = torch.argmax(outputs.logits, dim=2)

tokens = tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])

# ---- Step 5: Print every token and its label ----
print("\n=== TOKEN → LABEL (all) ===")
for token, pred in zip(tokens, predictions[0]):
    label = model.config.id2label[pred.item()]
    if label != "O":  # only print non-O labels
        print(f"  {token:20s} → {label}")

# ---- Step 6: Show detected skills ----
print("\n=== DETECTED SKILLS ===")
skills = []
current_skill = ""

for token, pred in zip(tokens, predictions[0]):
    label = model.config.id2label[pred.item()]

    if label == "B-Skills":
        if current_skill:
            skills.append(current_skill.strip())
        current_skill = token.replace("##", "")

    elif label == "I-Skills" and current_skill:
        if token.startswith("##"):
            current_skill += token[2:]
        else:
            current_skill += " " + token
    else:
        if current_skill:
            skills.append(current_skill.strip())
            current_skill = ""

if current_skill:
    skills.append(current_skill.strip())

print(skills if skills else "NO SKILLS FOUND")