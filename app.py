#!/usr/bin/env python3
"""
Simple Flask web application for GIF to OLED conversion
"""
import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename

from gif_to_oled import GifToOledConverter

# Configuration
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"
ALLOWED_EXTENSIONS = {"gif"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER
app.secret_key = "change-this-to-a-secret-key"


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    if request.method == "POST":
        if "giffile" not in request.files:
            error = "No file part"
        else:
            file = request.files["giffile"]
            if file.filename == "":
                error = "No selected file"
            elif not allowed_file(file.filename):
                error = "File type not allowed. Please upload a GIF."
            else:
                # Save uploaded file
                filename = secure_filename(file.filename)
                unique_name = f"{uuid.uuid4().hex}_{filename}"
                upload_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
                file.save(upload_path)

                try:
                    # Convert using GIF to OLED converter
                    converter = GifToOledConverter(upload_path)
                    if not converter.load_gif():
                        error = "Failed to load GIF for conversion."
                        return render_template("index.html", error=error)
                    
                    # output header filename
                    base = os.path.splitext(unique_name)[0]
                    output_filename = f"{base}.h"
                    output_path = os.path.join(app.config["OUTPUT_FOLDER"], output_filename)
                    converter.save_c_header(output_path)

                    # read generated code
                    with open(output_path, "r") as f:
                        c_code = f.read()

                    return render_template("result.html", code=c_code, filename=output_filename)
                except Exception as e:
                    error = f"Conversion error: {e}"
    
    return render_template("index.html", error=error)


@app.route("/download/<path:filename>")
def download_file(filename):
    # send the generated header file
    return send_from_directory(app.config["OUTPUT_FOLDER"], filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
