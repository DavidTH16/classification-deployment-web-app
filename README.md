# PyTorch Image Classification Web App

A full-stack machine learning web application that uses a pre-trained **PyTorch DenseNet121** model to classify images. The application is built with **Flask** and features a modern, drag-and-drop web interface for seamless image uploading and instant classification.

## Features

- **Deep Learning Classification:** Uses PyTorch's `DenseNet121` model pre-trained on ImageNet to predict image categories.
- **Accuracy Metric:** Calculates and displays the confidence percentage alongside the prediction.
- **Drag-and-Drop UI:** A modern, interactive drag-and-drop upload zone that provides a live thumbnail preview of your image before submitting.
- **Docker Ready:** Includes a `Dockerfile` and setup scripts for easy containerized deployment.

## Tech Stack

- **Backend:** Python, Flask, PyTorch, Torchvision
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Jinja2 Templates
- **Deployment/Ops:** Docker, Waitress (WSGI server)

## Getting Started

### Local Setup (Virtual Environment)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/bigvisionai/pytorch-web-app-deploy-azure.git
   cd pytorch-web-app-deploy-azure
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   # Using the provided script
   ./local_run.ps1  # Windows PowerShell
   # OR
   ./local_run.sh   # bash
   
   # Or manually with Waitress
   waitress-serve --port=5000 wsgi:app
   ```
   Open `http://localhost:5000` in your browser.

### Docker Setup

1. **Build the Docker Image:**
   ```bash
   docker build -t pytorch-webapp .
   ```

2. **Run the Docker Container:**
   ```bash
   ./docker_run.sh
   # OR manually
   docker run -d -p 5000:5000 pytorch-webapp
   ```
   Open `http://localhost:5000` in your browser.

## Usage

1. Navigate to the web app's home page.
2. Drag and drop a `.jpg`, `.jpeg`, or `.png` file into the upload zone, or click the zone to open your file browser.
3. A preview thumbnail of your image will appear.
4. Click the **Classify Image** button to run the model.
5. The result and the model's confidence accuracy will be displayed below the classification result.
