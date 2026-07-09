from flask import Flask, render_template, request, jsonify
from service import generate_qr

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():

    body = request.get_json(silent=True)
    if not body:
        return jsonify({'error': 'Request body must be JSON.'}), 400

    text = body.get('text', '').strip()
    ec_level = body.get('ec_level', 'M')

    if not text:
        return jsonify({'error': 'Text cannot be empty.'}), 400

    try:
        result = generate_qr(text, ec_level)
        return jsonify(result)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except Exception as exc:
        return jsonify({'error': f'Internal error: {exc}'}), 500


@app.route('/health')
def health():
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
