allowed_extension = ["jpg", "png", "jpeg"]
def allowed(image):
    return (
        "." in image.filename
        and image.filename.rsplit(".", 1)[1].lower() in allowed_extension
    )