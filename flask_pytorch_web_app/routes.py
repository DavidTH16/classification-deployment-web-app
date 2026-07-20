"""
routes.py
Creates all the routing plumbing work. Includes three routes:
- upload(): Handles the main page and file upload.
- send_file(filename): Serves uploaded images.
- prediction(filename): Handles model prediction logic and rendering.
"""
from flask import render_template, request, send_from_directory, flash, url_for, current_app as app
from .model import predict, supported_image_type
from . import photos

class DataObject():
    """Class to handle dynamic objects (text, images, buttons) for render_template."""
    pass

def checkFileType(f: str):
    """Verify if the uploaded file has a valid image extension."""
    return f.split('.')[-1] in ['jpg', 'jpeg', 'png', 'gif', 'svg', 'bmp']

def cleanString(v: str):
    """Clean the predicted class string for display."""
    out_str = v
    delm = ['_', '-', '.']
    for d in delm:
        out_str = out_str.split(d)
        out_str = " ".join(out_str)
    return out_str

@app.route('/uploads/<filename>')
def send_file(filename):
    """Serve uploaded images to the frontend."""
    return send_from_directory(app.config['UPLOADED_PHOTOS_DEST'], filename)

@app.route('/prediction/<filename>', methods=['GET', 'POST'])
def prediction(filename):
    """
    Handle the prediction logic.
    Takes the uploaded filename, runs the PyTorch model, and returns the result.
    """
    obj = DataObject
    obj.is_image_display = False
    obj.is_predicted = False
    if request.method == 'POST' and filename:
        val = app.config['UPLOADED_PHOTOS_DEST'] + filename
        obj.image = filename
        jf = url_for('static', filename='data/imagenet_class_index.json')
        if supported_image_type(val):
            p = predict(val, jf)
            if len(p) == 3:
                obj.is_image_display = True
                obj.is_predicted = True
                obj.value = cleanString(p[1])
                obj.accuracy = f"{p[2]:.2f}%"
                return render_template('/predict.html', obj=obj)
            else:
                flash(f'Something went wrong with prediction. Try a different image')
            return render_template('/predict.html', obj=obj)
        else:
            flash(f'Uploaded image is not supported by our model. Try a different image')
    return render_template('/upload.html', obj=obj)

@app.route('/', methods=['GET', 'POST'])
def upload():
    """Handle image uploading."""
    obj = DataObject
    obj.is_image_display = False
    obj.image = ""
    if request.method == 'POST' and 'image' in request.files:
        image_file = request.files['image']
        if checkFileType(image_file.filename):
            filename = photos.save(image_file)
            obj.image = filename
            obj.is_image_display = True
            obj.is_predicted = False
            return render_template('/predict.html', obj=obj)
        else:
            if image_file.filename:
                msg = f"{image_file.filename} is not an image file"
            else:
                msg = "Please select an image file"
            flash(msg)
        return render_template('/upload.html', obj=obj)
    return render_template('/upload.html', obj=obj)
