# Image/Text → ASCII Converter

A simple Python CLI to convert images to ASCII art or render text as ASCII art.

## Installation

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

- Image to ASCII:

```bash
python ascii_converter.py --image /path/to/image.jpg --width 120 --charset dense --invert
```

- Text to ASCII:

```bash
python ascii_converter.py --text "Hello, World!" --font slant --width 100
```

- List available text fonts:

```bash
python ascii_converter.py --list-fonts | head -50
```

- Save output to a file:

```bash
python ascii_converter.py -t "ASCII" -f standard -o out.txt
```

## Options

- `--image, -i`: Path to an input image (JPEG/PNG/etc.).
- `--text, -t`: Text to render in ASCII (pyfiglet).
- `--width, -w`: Output width in characters (default: 100).
- `--charset, -c`: Character set preset (`dense`, `standard`, `simple`) or custom chars.
- `--invert, -I`: Invert brightness mapping (good for dark terminals).
- `--aspect, -a`: Aspect correction factor for images (default: 0.55).
- `--font, -f`: pyfiglet font name for text rendering.
- `--list-fonts`: Show available pyfiglet fonts.
- `--output, -o`: Write result to a file instead of stdout.

## Notes

- Characters have different aspect ratios than pixels; tune `--aspect` to taste.
- Use `--invert` if the output looks "negative" in your terminal theme.