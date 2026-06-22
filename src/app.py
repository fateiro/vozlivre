from flask import Flask, request, render_template, send_file, jsonify
import os
import glob
import zipfile
import traceback
import threading
from pathlib import Path
from process_pdf import process_pdf
from process_tts import process_text

ROOT = Path(__file__).resolve().parent.parent

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

_task_lock = threading.Lock()
_task_status = {'step': '', 'done': True, 'success': False, 'error': None, 'download_url': None}


def _set_status(**kwargs):
    with _task_lock:
        _task_status.update(kwargs)


def _run_processing(filename, test_mode):
    try:
        def progress(msg):
            _set_status(step=msg)

        process_pdf(filename, test_mode=test_mode, progress_callback=progress)

        _set_status(step="Processando texto para TTS...")
        txt_files = sorted(glob.glob(str(ROOT / "texts" / "*_TTS.txt")))
        processed_files = []
        for f in txt_files:
            if '_Processado' not in f:
                process_text(f)
                out_path = f.replace('_TTS.txt', '_TTS_Processado.txt')
                if os.path.exists(out_path):
                    processed_files.append(out_path)

        _set_status(step="Gerando arquivo ZIP...")
        zip_filename = str(ROOT / "output" / "resultado_audiobook.zip")
        (ROOT / "output").mkdir(exist_ok=True)
        if os.path.exists(zip_filename):
            os.remove(zip_filename)

        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for pf in processed_files:
                zipf.write(pf, os.path.basename(pf))

        if os.path.exists("Glossario_Fonetico.md"):
            with zipfile.ZipFile(zip_filename, 'a', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write("Glossario_Fonetico.md", "Glossario_Fonetico.md")

        _set_status(step=f"Concluído! {len(processed_files)} capítulos gerados.", done=True, success=True, download_url='/download')

    except Exception as e:
        _set_status(step="Erro no processamento.", done=True, success=False, error=str(e) + "\n" + traceback.format_exc())


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    with _task_lock:
        if not _task_status['done']:
            return jsonify({'error': 'Já existe um processamento em andamento.'}), 409

    if 'file' not in request.files:
        return jsonify({'error': 'Nenhum arquivo enviado'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Arquivo inválido'}), 400

    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Apenas arquivos PDF são aceitos'}), 400

    test_mode = request.form.get('test_mode', 'false') == 'true'
    (ROOT / "source").mkdir(exist_ok=True)
    filename = str(ROOT / "source" / "uploaded_livro.pdf")
    file.save(filename)

    _set_status(step="Iniciando processamento...", done=False, success=False, error=None, download_url=None)

    thread = threading.Thread(target=_run_processing, args=(filename, test_mode), daemon=True)
    thread.start()

    return jsonify({'started': True})


@app.route('/status')
def status():
    with _task_lock:
        return jsonify(dict(_task_status))


@app.route('/download')
def download():
    zip_filename = str(ROOT / "output" / "resultado_audiobook.zip")
    if os.path.exists(zip_filename):
        return send_file(zip_filename, as_attachment=True, download_name="livro_processado_tts.zip")
    return "File not found", 404


if __name__ == '__main__':
    app.run(debug=True, port=5000)
