import io
from os import getcwd
import json
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image

# load the default weights from DenseNet121 model:
model = models.densenet121(weights=models.DenseNet121_Weights.DEFAULT)
# set mode as eval using current weights:
model.eval()

# apply some transformation before feed the model. DenseNet121 was trained
# using images of size (255,255).
def transform_image(image_bytes):
    my_transforms = transforms.Compose([transforms.Resize(255),
                                        transforms.CenterCrop(224),
                                        transforms.ToTensor(),
                                        transforms.Normalize(
                                            [0.485, 0.456, 0.406],
                                            [0.229, 0.224, 0.225])])
    image = Image.open(io.BytesIO(image_bytes))
    return my_transforms(image).unsqueeze(0)

def supported_image_type(img):
    try:
        image = Image.open(img)
        return image.mode == 'RGB'
    except:
        return False

# take the image, apply some transformations and feed the model. Then get the maximum probable
# value index from the output 
def predict(image_file, class_file):
    try:
        class_file = getcwd() + '/flask_pytorch_web_app/' + class_file
        imagenet_class_index = json.load(open(class_file))
        with open(image_file, 'rb') as f:
            image_bytes = f.read()
            tensor = transform_image(image_bytes=image_bytes)
            outputs = model.forward(tensor)
            _, y_hat = outputs.max(1)
            predicted_idx = str(y_hat.item())
        return imagenet_class_index[predicted_idx]
    except:
        print(f"Something went wrong with the model. May be image format is not supported")
        return []

#testing
def test():
    img = '/tmp/dog.jpg'
    cf = '/tmp/imagenet_class_index.json'

    p = predict(img, cf)
    print(f'Given image is: {p[1]}')

