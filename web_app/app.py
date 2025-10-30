import os
import threading
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from models import db, Scan
import scanner
import processor

# --- Configuração do App ---

app = Flask(__name__)

# Configuração do Banco de Dados
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'postgresql://scanner_user:supersecretpassword@localhost:5432/scanner_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializa o banco de dados com o app
db.init_app(app)

# Cria as tabelas do banco de dados (se não existirem)
with app.app_context():
    db.create_all()

# --- Definição dos Caminhos ---
# Estes caminhos são DENTRO do container
SCAN_BASE_PATH = "/app/scans"
CALIBRATION_PATH = os.path.join(SCAN_BASE_PATH, "calibration_images")
RAW_IMAGE_PATH = os.path.join(SCAN_BASE_PATH, "raw_images")
STL_MODEL_PATH = os.path.join(SCAN_BASE_PATH, "stl_models")

# Garante que os diretórios existam
os.makedirs(CALIBRATION_PATH, exist_ok=True)
os.makedirs(RAW_IMAGE_PATH, exist_ok=True)
os.makedirs(STL_MODEL_PATH, exist_ok=True)

# --- Funções de Processamento (Thread) ---

def run_scan_and_process(scan_id, nome, num_fotos, ip_ard, ip_cam):
    """
    Função executada em uma thread separada para não bloquear o servidor.
    """
    app_context = app.app_context()
    app_context.push()

    try:
        scan = db.session.get(Scan, scan_id)
        if not scan:
            print(f"Erro: Scan {scan_id} não encontrado.")
            return

        # --- 1. SCANNING ---
        print(f"Iniciando scan {nome}...")
        scan.status = "Scanning"
        db.session.commit()

        # Define o caminho para as imagens deste scan específico
        scan_image_folder = os.path.join(RAW_IMAGE_PATH, f"scan_{scan_id:04d}")
        os.makedirs(scan_image_folder, exist_ok=True)

        scanner.execute_scan(
            ip_ard=ip_ard,
            ip_cam=ip_cam,
            output_path=scan_image_folder,
            nome_base=nome,
            num_fotos=num_fotos
        )

        # --- 2. PROCESSING ---
        print(f"Iniciando processamento para {nome}...")
        scan.status = "Processing"
        db.session.commit()

        # Define o caminho do arquivo STL de saída
        output_stl_file = os.path.join(STL_MODEL_PATH, f"{nome}.stl")
        
        # Chama a lógica de processamento corrigida
        processor.generate_surface(
            calibration_path=CALIBRATION_PATH,
            image_folder=scan_image_folder,
            image_prefix=nome,
            output_stl_path=output_stl_file
        )

        # --- 3. COMPLETE ---
        print(f"Processamento concluído para {nome}.")
        scan.status = "Complete"
        scan.stl_file = output_stl_file # Salva o caminho do arquivo no DB
        db.session.commit()

    except Exception as e:
        print(f"Erro na thread do scan {scan_id}: {e}")
        try:
            scan = db.session.get(Scan, scan_id)
            if scan:
                scan.status = f"Error: {e}"
                db.session.commit()
        except Exception as db_e:
            print(f"Erro ao atualizar status de erro no DB: {db_e}")
    finally:
        app_context.pop()


# --- Rotas da API / Web ---

@app.route('/')
def index():
    """Página principal: mostra o formulário e a lista de scans."""
    scans = Scan.query.order_by(Scan.timestamp.desc()).all()
    return render_template('index.html', scans=scans)

@app.route('/start_scan', methods=['POST'])
def start_scan():
    """Recebe o formulário e inicia o processo de scan."""
    nome = request.form['nome']
    num_fotos = int(request.form['num_fotos'])
    ip_ard = request.form['ip_ard']
    ip_cam = request.form['ip_cam']

    # 1. Cria um registro no banco de dados
    new_scan = Scan(name=nome, status="Pending", num_fotos=num_fotos)
    db.session.add(new_scan)
    db.session.commit()
    
    # 2. Inicia a função de scan em uma thread separada
    scan_thread = threading.Thread(
        target=run_scan_and_process,
        args=(new_scan.id, nome, num_fotos, ip_ard, ip_cam)
    )
    scan_thread.start()

    return redirect(url_for('index'))

@app.route('/scan_status/<int:scan_id>')
def scan_status(scan_id):
    """API endpoint para verificar o status de um scan."""
    scan = db.session.get(Scan, scan_id)
    if not scan:
        return jsonify({"error": "Scan not found"}), 404
    
    return jsonify({
        "id": scan.id,
        "name": scan.name,
        "status": scan.status,
        "stl_file": scan.stl_file,
        "timestamp": scan.timestamp.isoformat()
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
