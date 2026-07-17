$env:FLASK_APP="wsgi.py"
$env:FLASK_DEBUG="0"
$env:APP_CONFIG_FILE="config.py"
$env:UPLOADED_PHOTOS_DEST="$PWD/tmp/images/"
$env:SECRET_KEY="abcd"

if (!(Test-Path -Path "$PWD/tmp/images/")) {
    New-Item -ItemType Directory -Force -Path "$PWD/tmp/images/"
}

.\venv\Scripts\waitress-serve --port=8000 wsgi:app
