import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import time
import sys
import logging

# This assumes you have an 'analyze_video.py' with the original single-person logic.
from analyze_video import process_video

# Configure professional logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - SERVER - %(message)s',
                    stream=sys.stdout)

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'mp4', 'mov', 'avi'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    """Checks if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/analyze', methods=['POST'])
def analyze_dance_video():
    """API endpoint to upload and analyze a video."""
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    # --- FIX: Changed 'filename' to 'file.filename' ---
    if file and allowed_file(file.filename):
        filename = secure_filename(f"{int(time.time())}_{file.filename}")
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(video_path)

        try:
            app.logger.info(f"✅ File received. Starting analysis on {filename}...")
            analysis_result = process_video(video_path)
            app.logger.info(f"✅ Analysis complete for {filename}. Sending response.")
            
            os.remove(video_path)
            
            if analysis_result is None:
                return jsonify({"error": "Failed to process video"}), 500
                
            return jsonify(analysis_result)

        except Exception as e:
            app.logger.error(f"An unexpected error occurred during analysis: {str(e)}")
            if os.path.exists(video_path):
                os.remove(video_path)
            # Returning a generic error message now, but logging the specific one.
            return jsonify({"error": "An unexpected error occurred on the server."}), 500
    else:
        return jsonify({"error": "File type not allowed"}), 400

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    
    app.run(host='0.0.0.0', use_reloader=False, debug=True)