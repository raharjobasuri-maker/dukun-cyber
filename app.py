import matplotlib
matplotlib.use('Agg')
from flask import Flask, render_template, request, jsonify, send_file
import google.generativeai as genai
import matplotlib.pyplot as plt
import os
import re
from docx import Document

app = Flask(__name__)
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('models/gemini-3.5-flash')

history = []

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analisa', methods=['POST'])
def analisa():
    data = request.json
    teks = data.get('teks', '')
    mode = data.get('mode', 'deep')
    
    # Instruksi AI agar mengeluarkan format persentase yang spesifik
    prompt = f"Analisis: {teks}. Mode: {mode}. Format: 1. Judul, 2. Poin Penting, 3. SENTIMEN: [Negatif: X%, Positif: Y%], 4. Kesimpulan."
    resp = model.generate_content(prompt)
    hasil = resp.text
    
    # Ekstraksi angka persentase
    neg_val, pos_val = 50, 50
    try:
        match = re.search(r'Negatif[: ]+(\d+)%[\s,]+Positif[: ]+(\d+)%', hasil, re.IGNORECASE)
        if match:
            neg_val = int(match.group(1))
            pos_val = int(match.group(2))
    except:
        pass
    
    history.append({'teks': teks, 'hasil': hasil})
    
    # Grafik Komparasi Atraktif
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.set_facecolor('#111')
    
    bars = ax.bar(['Negatif', 'Positif'], [neg_val, pos_val], color=['#ff0033', '#0066ff'], width=0.5)
    ax.set_ylim(0, 100)
    ax.set_title('Indeks Sentimen Publik (0-100%)', color='white', fontweight='bold')
    
    # Menambahkan label angka di atas batang grafik
    for bar in bars:
        height = bar.get_height()
        ax.annotate(f'{height}%', xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points", ha='center', color='white')
    
    plt.savefig('static/grafik.png')
    plt.close()
    
    return jsonify({"hasil": hasil, "grafik": "/static/grafik.png"})

@app.route('/download')
def download():
    doc = Document()
    doc.add_heading('LAPORAN INTELIJEN SIBER', 0)
    for entry in history:
        doc.add_paragraph(f"TARGET: {entry['teks']}")
        doc.add_paragraph(f"ANALISA:\n{entry['hasil']}")
        doc.add_paragraph("--------------------------------")
    file_path = "Laporan_Intelijen.docx"
    doc.save(file_path)
    return send_file(file_path, as_attachment=True)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5055)
