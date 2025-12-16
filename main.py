import tkinter as tk
from tkinter import messagebox, simpledialog
from tkinter.ttk import Button
from tkinter.filedialog import askopenfilename
from PIL import Image, ImageTk, UnidentifiedImageError, ImageFont, ImageDraw

# Define a reasonable size for the window on a large display
WINDOW_WIDTH, WINDOW_HEIGHT = 1200, 800

window = tk.Tk()
window.title("Water marker")
window.configure(background='lightgrey')
window.geometry(f'{WINDOW_WIDTH}x{WINDOW_HEIGHT}')

# --- Global Variables for Image Storage ---
# Stores the Tkinter-compatible image object for display
photo_image = None
# Stores the actual PIL Image object, which we will modify
original_pil_image = None

# --- Configure Grid Layout ---
window.grid_rowconfigure(0, weight=0)
window.grid_rowconfigure(1, weight=1)
window.grid_columnconfigure(0, weight=1)

# --- Button Frame (Container for buttons) ---
button_frame = tk.Frame(window, bg='lightgrey')
button_frame.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
button_frame.grid_columnconfigure(0, weight=1)
button_frame.grid_columnconfigure(1, weight=1)


def update_canvas(img_to_display: Image.Image):
    """Converts PIL image to PhotoImage and updates the canvas."""
    global photo_image

    canvas_w = canvas.winfo_width()
    canvas_h = canvas.winfo_height()

    # Calculate ratios to maintain aspect ratio for display
    img_width, img_height = img_to_display.size
    ratio_w = canvas_w / img_width
    ratio_h = canvas_h / img_height
    fit_ratio = min(ratio_w, ratio_h)

    # Create a resized copy for display only
    display_width = int(img_width * fit_ratio)
    display_height = int(img_height * fit_ratio)
    display_im = img_to_display.copy().resize((display_width, display_height))

    # Convert the resized image for Tkinter
    photo_image = ImageTk.PhotoImage(display_im)

    # Clear previous canvas content and draw new image
    canvas.delete("all")
    # Center the image on the canvas
    canvas.create_image(canvas_w / 2, canvas_h / 2, image=photo_image, anchor=tk.CENTER)


def buttonclick():
    """Opens file dialog, loads the image, stores it, and displays it."""
    global original_pil_image

    try:
        img_path = askopenfilename()
        if not img_path:
            return

        im = Image.open(img_path)

        # Store the original, unmodified PIL image
        original_pil_image = im.copy()

        # Display the image (it will be resized by update_canvas for fitting)
        update_canvas(original_pil_image)

    except UnidentifiedImageError:
        messagebox.showinfo(title='Upload Error',
                            message='Image could not be read, please make sure the selected file is a valid image.')


def WaterMarker():
    """Adds a watermark to the stored PIL image and updates the display."""
    global original_pil_image

    if original_pil_image is None:
        messagebox.showerror("Error", "Please upload an image first.")
        return

    user_input = simpledialog.askstring("Water marker", "Write your watermark here:")

    if user_input is not None and user_input.strip() != "":
        # We draw on the original_pil_image
        my_img = original_pil_image

        # Determine font size based on image size for better visibility
        img_width, img_height = my_img.size
        # Simple heuristic: font size is 5% of the image's height
        font_size = max(20, int(img_height * 0.05))

        try:
            # Attempt to use a common system font, falling back if necessary
            text_font = ImageFont.truetype('arial.ttf', font_size)
        except IOError:
            messagebox.showwarning("Font Warning", "Arial font not found. Using default PIL font.")
            text_font = ImageFont.load_default()
            font_size = 540  # Reset size for default font

        # Create a drawing context
        edit_img = ImageDraw.Draw(my_img)

        # Calculate text position (bottom right corner, with padding)
        text_bbox = edit_img.textbbox((0, 0), user_input, font=text_font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        # Position with padding from bottom/right edges (e.g., 20 pixels)
        padding = 20
        x = img_width - text_width - padding
        y = img_height - text_height - padding

        # Draw the text (e.g., white text with slight opacity)
        # Note: PIL text drawing is tricky for true transparency, but we can use color.
        # For simplicity, let's use a semi-transparent white (R,G,B,A) requires an RGBA image

        # Convert image to RGBA if not already for transparency
        if my_img.mode != 'RGBA':
            my_img = my_img.convert('RGBA')
            original_pil_image = my_img  # Update the global reference
            edit_img = ImageDraw.Draw(my_img)  # Redraw the context

        # Draw text with semi-transparent white color (255, 255, 255, 128)
        edit_img.text((x, y), user_input, font=text_font, fill=(255, 225, 255, 128))

        # Update the canvas to show the watermarked image
        update_canvas(original_pil_image)

    elif user_input is not None:
        messagebox.showwarning("Input Required", "Watermark text cannot be empty.")


# --- Button Definitions ---
button = tk.Button(button_frame, text="Upload Image", command=buttonclick)
button.grid(row=0, column=0, padx=5, pady=5)

button2 = Button(button_frame, text='Add Watermark', command=WaterMarker)
button2.grid(row=0, column=1, padx=5, pady=5)

# --- Canvas Definition ---
canvas = tk.Canvas(window, bg='white')
canvas.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)

window.mainloop()