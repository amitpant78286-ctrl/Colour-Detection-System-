import cv2
import pandas as pd
from tkinter import Tk
from tkinter.filedialog import askopenfilename

# Hide the root window of Tkinter
Tk().withdraw()

# Browse and select the image file (supports multiple formats)
img_path = askopenfilename(
    title="Select an image file",
    filetypes=[
        ("Image Files", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp"),
        ("All Files", "*.*")
    ]
)
if not img_path:
    print("No image selected.")
    exit()

# Browse and select the CSV file
csv_path = askopenfilename(
    title="Select colors.csv file",
    filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
)
if not csv_path:
    print("No CSV file selected.")
    exit()

# Load the original image
original_img = cv2.imread(img_path)
if original_img is None:
    print("Error loading the image. Make sure it's a valid image file.")
    exit()

original_height, original_width = original_img.shape[:2]

# Resize the image for display purposes (fit within 1000x800 window)
max_width = 1000
max_height = 800
scale = min(max_width / original_width, max_height / original_height, 1.0)
resized_img = cv2.resize(original_img, (int(original_width * scale), int(original_height * scale)), interpolation=cv2.INTER_AREA)
img = resized_img.copy()

# Global variables
clicked = False
r = g = b = x_pos = y_pos = 0

# Read the CSV file
index = ["color", "color_name", "hex", "R", "G", "B"]
try:
    csv = pd.read_csv(csv_path, names=index, header=None)
except Exception as e:
    print(f"Error reading CSV file: {e}")
    exit()

# Function to get the closest matching color name
def get_color_name(R, G, B):
    minimum = 10000
    cname = ""
    for i in range(len(csv)):
        d = abs(R - int(csv.loc[i, "R"])) + abs(G - int(csv.loc[i, "G"])) + abs(B - int(csv.loc[i, "B"]))
        if d <= minimum:
            minimum = d
            cname = csv.loc[i, "color_name"]
    return cname

# Mouse event function
def draw_function(event, x, y, flags, param):
    global b, g, r, x_pos, y_pos, clicked
    if event == cv2.EVENT_LBUTTONDBLCLK:
        clicked = True
        x_pos = x
        y_pos = y
        # Convert resized coordinates to original image coordinates
        orig_x = int(x / scale)
        orig_y = int(y / scale)
        b, g, r = original_img[orig_y, orig_x]
        b = int(b)
        g = int(g)
        r = int(r)

# Create OpenCV window
cv2.namedWindow('image', cv2.WINDOW_NORMAL)
cv2.setMouseCallback('image', draw_function)

# Main loop
while True:
    cv2.imshow("image", img)
    if clicked:
        # Display selected color at the top
        cv2.rectangle(img, (20, 20), (750, 60), (b, g, r), -1)
        text = get_color_name(r, g, b) + f' R={r} G={g} B={b}'
        text_color = (0, 0, 0) if r + g + b >= 600 else (255, 255, 255)
        cv2.putText(img, text, (50, 50), 2, 0.8, text_color, 2, cv2.LINE_AA)
        clicked = False

    # Press ESC key to exit
    if cv2.waitKey(20) & 0xFF == 27:
        break

cv2.destroyAllWindows()
