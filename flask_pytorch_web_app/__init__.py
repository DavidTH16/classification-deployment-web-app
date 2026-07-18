"""
creates an instance of app an retunr the instance it. This will 
keep our applicaction modular.

Flask is used due to its versatility of plugins. In this code, the 
plugin 'flask_uploads' acts as a helper to fetch the images from the user.

- UploadSet: it helps to identify the types of images we want to upload.
- Flask constructor: helper to set the application as development, production 
  or testing mode. As a good practice, we should override the default locations
  and confi paths.

"""

"""Initialize app."""
from flask import Flask
from flask_uploads import UploadSet, configure_uploads, IMAGES

photos = UploadSet('photos', IMAGES)

"""
core connection that wraps the python and connects with the html pages.
The context manager is a helper to control the lifetime cycle, close the app 
gracefully, handle errors or exceptions, without leaking any resources.
"""
def create_app():
    """Construct the core application."""
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object('config.Config')

    with app.app_context():            # open the app
        from . import routes           # import the routes in this folder
        configure_uploads(app, photos) # use the plugin. 
        return app
