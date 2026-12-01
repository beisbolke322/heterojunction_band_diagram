import sys
import json
from flask import Flask, request

app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    materials = []
    with open('mat_database/materials.json') as json_file:
        materials = json.load(json_file)

    return app.send_static_file('index.html')

@app.route('/physics/band_alignment', methods=['GET'])
def band_alignment():
    selected_material = request.args.get('material')
    if selected_material:
        selected_material = json.loads(request.args.get('material'))
        return band_alignment_wrapper(selected_material)
    else:
        return "Invalid request. Please provide a material."

def band_alignment_wrapper(selected_material):
    # Your code for the band alignment functions goes here
    pass

if __name__ == "__main__":
    app.run(debug=True)

