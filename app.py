from flask import Flask, request, jsonify
from flask import send_from_directory
from flask_cors import CORS
from sf_simulator import calc_starforce

# Initialize Flask app
app = Flask(__name__)
# Enable CORS for development (allowing frontend from other ports to access this API)
CORS(app)
@app.route("/")
def root():
    return send_from_directory(".", "index.html")

@app.route('/calculate', methods=['POST'])
def calculate_starforce():
    """
    API endpoint to run the Star Force simulation based on JSON input.
    """
    # 1. Get data from the frontend request
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    try:
        # 2. Extract and cast inputs. Use defaults if not present/valid.
        start = int(data.get('start', 0))
        end = int(data.get('end', 22))
        item_level = int(data.get('item_level', 200))
        num_trials = int(data.get('num_trials', 1000))
        
        # Options are boolean flags or strings
        mvp = data.get('mvp') if data.get('mvp') != 'none' else None
        safeguard = bool(data.get('safeguard', False))
        reduced_meso = bool(data.get('reduced_meso', False))
        reduced_boom = bool(data.get('reduced_boom', False))
        starcatch = bool(data.get('starcatch', False))
        
        # Simple validation
        if start >= end or end > 30 or start < 0 or item_level < 100 or num_trials <= 0:
             return jsonify({"error": "Invalid simulation parameters."}), 400

        # 3. Run the core simulation function
        results = calc_starforce(
            start=start,
            end=end,
            item_level=item_level,
            mvp=mvp,
            num_trials=num_trials,
            safeguard=safeguard,
            reduced_boom=reduced_boom,
            reduced_meso=reduced_meso,
            starcatch=starcatch
        )

        # 4. Return results as JSON
        return jsonify(results), 200

    except Exception as e:
        app.logger.error(f"Error during calculation: {e}")
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

if __name__ == '__main__':
    # To run this file: flask run
    # Or for development: python app.py
    # Debug is set to True for easy development, but should be False in production
    app.run(debug=True)