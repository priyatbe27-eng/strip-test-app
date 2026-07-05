import cv2
import numpy as np

def analyze_strip(image_bytes):
    # Convert uploaded bytes into an OpenCV image
    np_arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if img is None:
        return {"error": "Could not read image"}

    h, w, _ = img.shape

    # Crop to the same region as our on-screen guide box:
    # top: 45%-57% of height, left: 20%-80% of width
    y1 = int(h * 0.45)
    y2 = int(h * 0.57)
    x1 = int(w * 0.20)
    x2 = int(w * 0.80)
    cropped = img[y1:y2, x1:x2]

    # Convert to grayscale
    gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)

    # Average each column's brightness (collapse vertically)
    column_profile = np.mean(gray, axis=0)

    # Background = brightest area (blank strip background)
    background = np.max(column_profile)

    # A "line" is a dip in brightness below a threshold
    threshold_ratio = 0.85  # tuneable
    threshold = background * threshold_ratio

    # Find columns where brightness dips below threshold
    is_line = column_profile < threshold

    # Group consecutive dipping columns into single lines
    lines = []
    in_line = False
    start = 0
    for i, val in enumerate(is_line):
        if val and not in_line:
            in_line = True
            start = i
        elif not val and in_line:
            in_line = False
            end = i
            region = column_profile[start:end]
            min_val = np.min(region)
            intensity = round((background - min_val) / background * 100, 1)
            lines.append({"position": (start + end) // 2, "intensity": intensity})
    if in_line:
        region = column_profile[start:]
        min_val = np.min(region)
        intensity = round((background - min_val) / background * 100, 1)
        lines.append({"position": start, "intensity": intensity})

    # Sort by position (left to right = C line first, then T lines)
    lines.sort(key=lambda l: l["position"])

    num_lines = len(lines)

    if num_lines == 0:
        status = "Invalid"
    elif num_lines == 1:
        status = "Negative"
    elif num_lines == 2:
        status = "Positive"
    elif num_lines >= 3:
        status = "Strongly Positive"

    return {
        "lines_detected": num_lines,
        "status": status,
        "lines": lines
    }



