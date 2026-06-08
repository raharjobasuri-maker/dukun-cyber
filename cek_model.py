import google.generativeai as genai
import os
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
print("DAFTAR MODEL YANG TERSEDIA:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(f"Gunakan ID ini: '{m.name}'")
