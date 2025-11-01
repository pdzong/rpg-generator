from flask import Flask, render_template, request, jsonify
from main import generate

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate_character():
    try:
        data = request.get_json()
        description = data.get('description', '')

        if not description:
            return jsonify({'error': 'Description is required'}), 400

        character, image_base64 = generate(description)

        return jsonify({
            'success': True,
            'character': character.model_dump(),
            'image': image_base64
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='localhost', port=9999, debug=True)