# DreamyGen✨ — QR Code Generator

A beautiful, fast, and easy-to-use QR code generator built with Flask, Pillow and qrcode[pil] with a dreamy interface featuring animated twinkling stars and a soft pink aesthetic.

Check it out here: https://dreamygen.onrender.com/

## Features

 **Beautiful Interface** - Elegant dark theme with animated twinkling stars in multiple colors and ambient blob effects

 **Easy to Use** - Simple one-click QR code generation for URLs or any text

 **Error Correction** - Choose from 4 error correction levels (L, M, Q, H) to optimize QR code scannability

 **Fast Generation** - Instant QR code generation with real-time feedback

 **Download Support** - Save generated QR codes as PNG images with meaningful filenames

 **Multicolor Stars** - 18 different vibrant star colors that twinkle across the background

## Getting Started

### Prerequisites

- Python 3.7+
- pip (Python package manager)

## Usage

1. Enter a URL or text in the input field
2. Choose your desired error correction level:
   - **L** - Low (7% recovery)
   - **M** - Medium (15% recovery) - default
   - **Q** - High (25% recovery)
   - **H** - Max (30% recovery)
3. Click "Generate ✨"
4. Download the QR code or scan directly

## Project Structure

```
qr-generator/
├── main.py                 # Flask application entry point
├── service.py              # QR code generation logic
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── qr/                    # QR encoding module (internal)
│   ├── __init__.py
│   ├── encoder.py         # QR encoding algorithms
│   ├── error_correction.py # Error correction implementation
│   ├── format_info.py     # Format information encoding
│   ├── masking.py         # QR masking patterns
│   ├── matrix.py          # QR matrix generation
│   └── renderer.py        # Rendering utilities
├── static/                # Frontend assets
│   ├── style.css          # Styling with dreamy theme
│   └── script.js          # Interactive features and star animation
└── templates/             # HTML templates
    └── index.html         # Main page
```

## API Endpoints

### `GET /`
Returns the main HTML page.

### `POST /generate`
Generates a QR code for the provided text.

**Request Body:**
```json
{
  "text": "https://example.com",
  "ec_level": "M"
}
```

**Response:**
```json
{
  "image_b64": "iVBORw0KGgoAAAANSUhEUgAAA...",
  "ec_level": "M"
}
```

### `GET /health`
Health check endpoint. Returns `{"status": "ok"}`.

## Technology Stack

- **Backend**: Flask 2.3.0+
- **QR Code Generation**: qrcode[pil] 7.4.2+
- **Image Processing**: Pillow 10.0.0+
- **Frontend**: Vanilla JavaScript, HTML5, CSS3

## Features Explained

### Error Correction Levels

Error correction allows QR codes to be scanned even if partially damaged:
- **L (Low)** - Up to 7% of code can be recovered
- **M (Medium)** - Up to 15% of code can be recovered (recommended)
- **Q (High)** - Up to 25% of code can be recovered
- **H (Max)** - Up to 30% of code can be recovered

Higher levels create larger QR codes but provide better reliability.

### Twinkling Stars Animation

The background features 18 different colored stars that twinkle smoothly across the page. The colors include:
- Pastels: soft pink, lavender, mint green
- Vibrant: hot pink, bright blue, emerald
- Warm: golden, coral, peachy
- Cool: cyan, sky blue
- And more...

Each star pulses independently with smooth alpha transitions for a dreamy effect.

## Customization

### Colors

You can customize the star colors by editing `static/script.js`. Modify the `COLORS` array in the `initStars()` function to add or change colors.

### Theme

The entire theme can be customized through CSS variables in `static/style.css`:
- `--bg`: Background color
- `--pink-1` through `--pink-4`: Pink palette
- `--text`, `--text-2`, `--text-3`: Text colors


### Building Custom QR Encoders

The `qr/` module provides internal QR encoding functionality if you want to implement custom encoding logic. See the individual modules for more details.


This project is open source and available for personal and commercial use.

---

**Created with** 💜

**Happy QR code generating!** 🌸
