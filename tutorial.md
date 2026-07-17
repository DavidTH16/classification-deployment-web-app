# How to Deploy a Computer Vision Model: A Beginner's Tutorial

Have you ever wondered how to take a powerful Machine Learning model and turn it into a web application that anyone can use? In this tutorial, we will break down the big picture of how to deploy a real Computer Vision pipeline from zero. 

By the end of this guide, you will understand the architecture of a real-world web app that takes an image upload, processes it through a PyTorch model, and displays the prediction back to the user.

---

## 1. The Big Picture

Deploying an AI model typically involves three major pieces working together:

1. **The Model Pipeline (The Brains)**: This is where we load our AI model (in our case, PyTorch), take an image, transform it into a format the model understands (tensors), and generate a prediction.
2. **The Backend Web Server (The Bridge)**: We need a server to handle HTTP requests. When a user uploads a photo, the server receives it, passes it to the Model Pipeline, and returns the result. We use **Flask**, a lightweight Python framework, for this.
3. **The User Interface (The Face)**: This is the HTML/CSS that the user interacts with in their browser to upload the image and view the results.

---

## 2. Setting Up Your Environment

Before writing any code, we need to set up an isolated environment to install our dependencies.

```powershell
# 1. Create a virtual environment
python -m venv venv

# 2. Activate the environment (Windows)
.\venv\Scripts\Activate.ps1

# 3. Install the required libraries
pip install Flask Flask-Reuploaded torch torchvision Pillow
```

- **Flask & Flask-Reuploaded**: Used to create the web server and handle secure file uploads.
- **torch & torchvision**: PyTorch libraries used to load our AI model and process images.
- **Pillow**: An image processing library to open and read image files.

---

## 3. The Brains: Building the Model Pipeline (`model.py`)

The heart of our application is the AI model. We don't need to train a model from scratch; we can use a **pre-trained model** that has already learned to recognize thousands of objects.

We will use `DenseNet121`, a highly accurate vision model provided by PyTorch.

```python
import io
import json
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image

# 1. Load the pre-trained DenseNet121 model
model = models.densenet121(weights=models.DenseNet121_Weights.DEFAULT)

# 2. Switch the model to "evaluation" mode (disables training features)
model.eval()
```

### Transforming the Image
AI models don't understand JPEG or PNG files. They only understand numbers (Tensors). We must define a transformation pipeline to convert our uploaded image into the exact format the model expects.

```python
def transform_image(image_bytes):
    # Resize, crop, and normalize the image exactly how DenseNet expects it
    my_transforms = transforms.Compose([
        transforms.Resize(255),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(
            [0.485, 0.456, 0.406], # Mean
            [0.229, 0.224, 0.225]  # Standard Deviation
        )
    ])
    image = Image.open(io.BytesIO(image_bytes))
    return my_transforms(image).unsqueeze(0)
```

### Making the Prediction
Finally, we pass the transformed image to the model and map the output to a human-readable label using an ImageNet class index file.

```python
def predict(image_path, class_file_path):
    # Load the dictionary that maps ID numbers to animal/object names
    imagenet_class_index = json.load(open(class_file_path))
    
    with open(image_path, 'rb') as f:
        image_bytes = f.read()
        
        # 1. Transform the image
        tensor = transform_image(image_bytes)
        
        # 2. Get the prediction from the model
        outputs = model.forward(tensor)
        _, y_hat = outputs.max(1)
        predicted_idx = str(y_hat.item())
        
    # 3. Return the human-readable name
    return imagenet_class_index[predicted_idx]
```

---

## 4. The Bridge: Creating the Web Server (`routes.py`)

Now that our AI can classify images, we need a way for users to send images to it over the internet. This is where Flask comes in.

We define "routes" (URLs) that dictate what happens when a user visits our page.

### The Upload Route
When the user visits the home page `/`, we display an upload form. When they submit an image, we save it securely.

```python
from flask import render_template, request, flash
from flask import current_app as app
from . import photos # Our Flask-Reuploaded instance

@app.route('/', methods=['GET', 'POST'])
def upload():
    # If the user submitted a form with an image
    if request.method == 'POST' and 'image' in request.files:
        image_file = request.files['image']
        
        # Save the image to our server's hard drive
        filename = photos.save(image_file)
        
        # Redirect to the prediction page
        return render_template('predict.html', image=filename)
        
    # Otherwise, just show the blank upload page
    return render_template('upload.html')
```

### The Prediction Route
Once the image is saved, we trigger our `predict()` function from `model.py` and pass the result back to the user.

```python
from .model import predict

@app.route('/prediction/<filename>', methods=['GET', 'POST'])
def prediction(filename):
    if request.method == 'POST':
        # Get the absolute path of the saved image
        image_path = app.config['UPLOADED_PHOTOS_DEST'] + filename
        class_file = 'static/data/imagenet_class_index.json'
        
        # Let our AI do the work!
        prediction_result = predict(image_path, class_file)
        
        # Render the HTML page, passing the prediction result so the user can see it
        return render_template('predict.html', result=prediction_result, image=filename)
        
    return render_template('upload.html')
```

---

## 5. The Face: User Interface (HTML)

Flask uses a templating engine called **Jinja2**. This allows us to write standard HTML but inject Python variables (like our `prediction_result`) directly into the page!

**`upload.html`**: A simple form that allows file selection.
```html
<form method="POST" enctype="multipart/form-data" action="/">
    <input type="file" name="image">
    <input type="submit" value="Upload">
</form>
```

**`predict.html`**: Displays the uploaded image and the AI's prediction.
```html
<!-- If we have a prediction result from Python, show it! -->
{% if result %}
    <h1> Classification Result: {{ result[1] }} </h1> 
{% else %}
    <!-- Otherwise, show a button to run the classification -->
    <form method="POST" action="/prediction/{{ image }}">
        <input type="submit" value="Classify Image">
    </form>
{% endif %}

<!-- Show the image the user uploaded -->
<img src="/uploads/{{ image }}" alt="User Image">
```

---

## 6. Running the App

To tie it all together and run it in a production-like environment on Windows, we use a WSGI server called **Waitress**. 

We set our environment variables to configure Flask, make sure our image upload directory exists, and start the server:

```powershell
# local_run.ps1
$env:FLASK_APP="wsgi.py"
$env:UPLOADED_PHOTOS_DEST="$PWD/tmp/images/"

# Start the server on port 8000
waitress-serve --port=8000 wsgi:app
```

> [!TIP]
> **Why Waitress?**
> While Flask has a built-in development server (via `flask run`), it is not designed to handle multiple concurrent users securely. A dedicated WSGI server like Waitress (for Windows) or Gunicorn (for Linux) is required for real deployments!

---

## Summary
You've just learned the complete lifecycle of a Computer Vision web app! 
1. **Model**: You learned how to load a pre-trained PyTorch model and prepare tensors.
2. **Backend**: You learned how to route HTTP traffic and save user uploads using Flask.
3. **Frontend**: You learned how to inject AI results dynamically into HTML.

With this foundation, you can swap out `DenseNet121` for any other model—whether it's an object detector, a text generator, or a custom model you trained yourself!
