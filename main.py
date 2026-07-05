from flask import Flask, render_template, request
from detect_strip import analyze_strip

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('patient_form.html')

@app.route('/new-test', methods=['POST'])
def new_test():
    patient_id = request.form.get('patient_id')
    name = request.form.get('name')
    age = request.form.get('age')
    return render_template('capture.html', patient_id=patient_id, name=name, age=age)

@app.route('/analyze', methods=['POST'])
def analyze():
    patient_id = request.form.get('patient_id')
    name = request.form.get('name')
    age = request.form.get('age')
    strip_image = request.files.get('strip_image')

    if not strip_image:
        return "No image received."

    image_bytes = strip_image.read()
    print("DEBUG: filename =", strip_image.filename)
    print("DEBUG: content type =", strip_image.content_type)
    print("DEBUG: bytes length =", len(image_bytes))
    result = analyze_strip(image_bytes)
    print("DEBUG RESULT:", result)
    return render_template('result.html', patient_id=patient_id, name=name, age=age, result=result)

if __name__ == '__main__':
    app.run(debug=True)