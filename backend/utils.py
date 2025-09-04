import cv2
import numpy as np

def estimate_volume(image_path):
    """
    Approximate food volume using image area (basic estimation).
    This can be replaced with a depth-camera-based approach for accuracy.
    """
    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blurred, 100, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    total_area = sum(cv2.contourArea(c) for c in contours)
    volume_estimate = round(total_area / 1000, 2)  # arbitrary scaling factor
    return volume_estimate
