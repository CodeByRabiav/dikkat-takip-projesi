from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import datetime

app = Flask(__name__)
CORS(app)  # Web arayüzünden erişime izin verir

# Veritabanı ayarı (SQLite kullanıyoruz)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attention.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Veritabanı modeli
class AttentionLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    blink_count = db.Column(db.Integer)
    attention = db.Column(db.Integer)
    eye_status = db.Column(db.String(10))
    gaze = db.Column(db.String(10))

# POST endpoint - veri alma
@app.route('/api/attention/log', methods=['POST'])
def log_attention():
    data = request.json
    log = AttentionLog(
        blink_count=data.get('blink_count', 0),
        attention=data.get('attention', 0),
        eye_status=data.get('eye_status', 'Unknown'),
        gaze=data.get('gaze', 'Unknown')
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({'message': 'Veri kaydedildi'}), 201

# GET endpoint - tüm verileri döner
@app.route('/api/attention/logs', methods=['GET'])
def get_logs():
    logs = AttentionLog.query.order_by(AttentionLog.timestamp.desc()).all()
    result = []
    for log in logs:
        result.append({
            'timestamp': log.timestamp.isoformat(),
            'blink_count': log.blink_count,
            'attention': log.attention,
            'eye_status': log.eye_status,
            'gaze': log.gaze
        })
    return jsonify(result)
from flask import render_template  # En üste ekle
import pandas as pd
from flask import send_file
from io import BytesIO

@app.route('/api/attention/export/excel', methods=['GET'])
def export_excel():
    logs = AttentionLog.query.order_by(AttentionLog.timestamp.desc()).all()
    data = [{
        'timestamp': log.timestamp,
        'blink_count': log.blink_count,
        'attention': log.attention,
        'eye_status': log.eye_status,
        'gaze': log.gaze
    } for log in logs]

    df = pd.DataFrame(data)
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Attention Logs')
    output.seek(0)

    return send_file(output, download_name="attention_logs.xlsx", as_attachment=True)
from flask import make_response
from xhtml2pdf import pisa
from io import StringIO

@app.route('/api/attention/export/pdf', methods=['GET'])
def export_pdf():
    logs = AttentionLog.query.order_by(AttentionLog.timestamp.desc()).all()
    html = "<h1>Dikkat Verisi Raporu</h1><table border='1'><tr><th>Zaman</th><thBlink></th><th>Attention</th><th>Eye</th><th>Gaze</th></tr>"
    for log in logs:
        html += f"<tr><td>{log.timestamp}</td><td>{log.blink_count}</td><td>{log.attention}</td><td>{log.eye_status}</td><td>{log.gaze}</td></tr>"
    html += "</table>"

    pdf_stream = BytesIO()
    pisa.CreatePDF(StringIO(html), dest=pdf_stream)
    pdf_stream.seek(0)

    return send_file(pdf_stream, download_name="attention_logs.pdf", as_attachment=True)

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


if __name__ == "__main__":
    with app.app_context():
        db.create_all()   # Veritabanı tablolarını oluşturur
    app.run(debug=True)    # Flask uygulamasını çalıştırır
