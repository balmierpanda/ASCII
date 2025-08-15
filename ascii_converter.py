#!/usr/bin/env python3

import argparse
import os
import sys
from typing import Tuple

try:
	from PIL import Image
except ImportError:
	Image = None  # type: ignore

try:
	from pyfiglet import Figlet
except ImportError:
	Figlet = None  # type: ignore


DENSE_CHARSET = "@%#*+=-:. "
STANDARD_CHARSET = (
	"$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. "
)
SIMPLE_CHARSET = "#*+=-:. "


def validate_dependencies(require_image: bool, require_text: bool) -> None:
	missing = []
	if require_image and Image is None:
		missing.append("pillow")
	if require_text and Figlet is None:
		missing.append("pyfiglet")
	if missing:
		sys.stderr.write(
			"Missing dependencies: {}. Install with: pip install {}\n".format(
				", ".join(missing), " ".join(missing)
			)
		)
		sys.exit(1)


def resolve_charset(name_or_chars: str, invert: bool) -> str:
	name = name_or_chars.lower().strip()
	if name in {"dense", "d"}:
		charset = DENSE_CHARSET
	elif name in {"standard", "s"}:
		charset = STANDARD_CHARSET
	elif name in {"simple", "lite", "l"}:
		charset = SIMPLE_CHARSET
	else:
		# Custom character set provided by user
		charset = name_or_chars
	if invert:
		charset = charset[::-1]
	return charset


def compute_target_size(original_size: Tuple[int, int], target_width: int, aspect_correction: float) -> Tuple[int, int]:
	original_width, original_height = original_size
	if target_width <= 0:
		raise ValueError("target_width must be positive")
	aspect_ratio = original_height / float(original_width)
	# Characters are typically taller than they are wide; adjust using aspect_correction
	target_height = max(1, int(round(aspect_ratio * target_width * aspect_correction)))
	return target_width, target_height


def image_to_ascii(image_path: str, width: int, charset: str, aspect_correction: float) -> str:
	if Image is None:
		raise RuntimeError("Pillow is not installed")
	if not os.path.exists(image_path):
		raise FileNotFoundError(f"Image not found: {image_path}")

	with Image.open(image_path) as img:
		# Convert to grayscale and resize with aspect correction
		img = img.convert("L")
		new_size = compute_target_size(img.size, width, aspect_correction)
		img = img.resize(new_size)

	pixels = img.getdata()
	range_max = max(1, len(charset) - 1)
	# Map grayscale [0..255] to charset indices [0..len-1]
	chars = [charset[int((pixel / 255.0) * range_max)] for pixel in pixels]

	# Assemble lines
	lines = []
	for i in range(0, len(chars), img.width):
		lines.append("".join(chars[i : i + img.width]))
	return "\n".join(lines)


def text_to_ascii(text: str, font: str, width: int) -> str:
	if Figlet is None:
		raise RuntimeError("pyfiglet is not installed")
	fig = Figlet(font=font, width=width)
	return fig.renderText(text)


def parse_args(argv: list[str]) -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description="Convert images or text into ASCII art",
		formatter_class=argparse.ArgumentDefaultsHelpFormatter,
	)

	group = parser.add_mutually_exclusive_group(required=True)
	group.add_argument("--image", "-i", type=str, help="Path to an input image file")
	group.add_argument("--text", "-t", type=str, help="Text to render as ASCII art")

	parser.add_argument("--width", "-w", type=int, default=100, help="Output width in characters")
	parser.add_argument(
		"--charset",
		"-c",
		type=str,
		default="dense",
		help="Character set name (dense, standard, simple) or a custom characters string",
	)
	parser.add_argument(
		"--invert",
		"-I",
		action="store_true",
		help="Invert brightness mapping (useful for dark terminals)",
	)
	parser.add_argument(
		"--aspect",
		"-a",
		type=float,
		default=0.55,
		help="Aspect correction factor for image mode (height scaling)",
	)
	parser.add_argument(
		"--font",
		"-f",
		type=str,
		default="standard",
		help="pyfiglet font to use for text mode",
	)
	parser.add_argument(
		"--list-fonts",
		action="store_true",
		help="List available pyfiglet fonts and exit",
	)
	parser.add_argument(
		"--output",
		"-o",
		type=str,
		help="Write ASCII art to this file instead of stdout",
	)

	return parser.parse_args(argv)


def main(argv: list[str]) -> int:
	args = parse_args(argv)

	if args.list_fonts:
		validate_dependencies(require_image=False, require_text=True)
		fig = Figlet()
		fonts = fig.getFonts()
		print("\n".join(sorted(fonts)))
		return 0

	is_image_mode = args.image is not None
	is_text_mode = args.text is not None

	validate_dependencies(require_image=is_image_mode, require_text=is_text_mode)

	charset = resolve_charset(args.charset, args.invert)

	if is_image_mode:
		ascii_art = image_to_ascii(args.image, args.width, charset, args.aspect)
	else:
		ascii_art = text_to_ascii(args.text, args.font, args.width)

	if args.output:
		with open(args.output, "w", encoding="utf-8") as f:
			f.write(ascii_art)
	else:
		print(ascii_art)
	return 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))