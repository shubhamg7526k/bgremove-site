from flask import Flask, render_template, request, send_file
from rembg import remove, new_session
from PIL import Image, ImageFilter, ImageEnhance
import io

app = Flask(__name__)

# High-quality AI model
session = new_session("isnet-general-use")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/remove-bg", methods=["POST"])
def remove_bg():
    print("Processing image...")

    file = request.files.get("image")
    if not file:
        return "No file", 400

    input_bytes = file.read()

    # Step 1 — AI background removal
    output_bytes = remove(
        input_bytes,
        session=session,
        alpha_matting=True,
        alpha_matting_foreground_threshold=270,
        alpha_matting_background_threshold=5,
        alpha_matting_erode_size=3
    )

    # Step 2 — Open result image
    img = Image.open(io.BytesIO(output_bytes)).convert("RGBA")

    # Step 3 — Upscale (restore quality)
    w, h = img.size
    img = img.resize((w*2, h*2), Image.LANCZOS)

    # Step 4 — Smooth pixelation
    img = img.filter(ImageFilter.SMOOTH_MORE)

    # Step 5 — Sharpen edges
    img = img.filter(ImageFilter.UnsharpMask(radius=1.8, percent=160, threshold=2))

    # Step 6 — Slight contrast boost
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.12)

    # Step 7 — Send image back
    output = io.BytesIO()
    img.save(output, format="PNG")
    output.seek(0)

    return send_file(
        output,
        mimetype="image/png",
        as_attachment=True,
        download_name="bgremoved.png"
    )

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)