import cv2
import numpy as np
import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def detect_skew_angle(gray):
    # Binarización suave solo para detectar líneas
    blur = cv2.GaussianBlur(gray, (9, 9), 0)
    _, thresh = cv2.threshold(
        blur, 0, 255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    coords = np.column_stack(np.where(thresh > 0))
    if len(coords) < 1000:
        return 0  # no hay texto suficiente

    angle = cv2.minAreaRect(coords)[-1]

    if angle < -45:
        angle = angle + 90

    return -angle


def rotate_if_needed(image, angle):
    # Solo rotar si el ángulo es significativo
    if abs(angle) < 1.5 or abs(angle) > 15:
        return image

    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)

    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    return cv2.warpAffine(
        image, M, (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE
    )


def preprocess(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Detectar inclinación SIN destruir texto
    angle = detect_skew_angle(gray)
    corrected = rotate_if_needed(gray, angle)

    # Preprocesado ligero
    denoise = cv2.fastNlMeansDenoising(corrected, None, 20, 7, 21)
    # cv2.imwrite("1_gray.png", gray)
    # cv2.imwrite("2_rotated.png", corrected)
    # cv2.imwrite("3_final.png", denoise)

    return denoise


def ocr(image):
    pil = Image.fromarray(image)

    config = r'--oem 3 --psm 6'
    #config = r'--oem 3 --psm 6 -c textord_heavy_nr=1'
    #config = r'--oem 3 --psm 3'
    return pytesseract.image_to_string(pil, lang="eng", config=config)


if __name__ == "__main__":
    img_path = "images/image.jpg"

    processed = preprocess(img_path)
    text = ocr(processed)
    
    cv2.imwrite("debug_preprocesado.png", processed)

    print("Texto OCR:")
    print(text)
