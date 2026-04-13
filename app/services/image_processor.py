from PIL import Image as PILImage, ImageFilter
import cv2
import numpy as np

def apply_transformations(input_path: str, output_path: str, params: dict):
    # Load Image using Pillow
    img = PILImage.open(input_path)

    # 1. Resize Optimization
    if params.get("resize"):
        w = params["resize"].get("width", img.width)
        h = params["resize"].get("height", img.height)
        img = img.resize((w, h), PILImage.Resampling.LANCZOS)

    # 2. Crop
    if params.get("crop"):
        c = params["crop"]
        img = img.crop((c.get("left", 0), c.get("top", 0), c.get("right", img.width), c.get("bottom", img.height)))

    # 3. Rotate
    if params.get("rotate"):
        img = img.rotate(params["rotate"], expand=True)

    # 4. Built-In Filters
    filter_type = params.get("filter")
    if filter_type == "grayscale":
        img = img.convert("L")
    elif filter_type == "blur":
        img = img.filter(ImageFilter.BLUR)
    elif filter_type == "edge":
        img = img.filter(ImageFilter.FIND_EDGES)

    # 5. AI Face Detection via OpenCV
    if params.get("detect_faces"):
        # Convert PIL to Numpy/OpenCV array format
        open_cv_image = np.array(img.convert('RGB'))
        open_cv_image = open_cv_image[:, :, ::-1].copy() # Convert RGB to BGR
        
        # Load pre-trained Haar Cascade
        gray = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        # Draw bounding boxes
        for (x, y, w, h) in faces:
            cv2.rectangle(open_cv_image, (x, y), (x+w, y+h), (0, 255, 0), 3)
            
        # Convert back to PIL
        open_cv_image = cv2.cvtColor(open_cv_image, cv2.COLOR_BGR2RGB)
        img = PILImage.fromarray(open_cv_image)

    # 6. Format Conversion & Compression Logic
    fmt = params.get("format", "JPEG").upper()
    if fmt == "JPG": fmt = "JPEG"
    
    save_kwargs = {"format": fmt}
    if fmt in ["JPEG", "WEBP"]:
        save_kwargs["quality"] = 85
        save_kwargs["optimize"] = True

    # Strip alpha channel if saving as JPEG
    if fmt == "JPEG" and img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    img.save(output_path, **save_kwargs)
    return output_path
