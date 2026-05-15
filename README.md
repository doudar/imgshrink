# imgshrink

imgshrink is a small desktop utility for shrinking images until they are under a target file size. It uses a simple Tkinter interface, so you can choose a folder or single image file, set a maximum size in KB, and decide whether to overwrite originals or save resized copies.

![Screenshot of imgshrink](Screenshot.png)

## Features

- Scans the selected folder, with optional recursive subfolder scanning, or processes one selected image file.
- Supports common image formats: JPG, JPEG, PNG, BMP, and WebP.
- Shrinks images in place by default, or saves resized copies with custom appended text.
- Preserves common EXIF orientation for phone photos before saving.
- Shows progress and results in a built-in log window.
- Runs processing in a background thread so the UI stays responsive.

## Requirements

- Python 3.9 or newer recommended
- Pillow
- Tkinter, which is included with most standard Python installs

## Installation

Clone the repository and install the Python dependency:

```bash
git clone <repository-url>
cd imgshrink
python -m pip install -r requirements.txt
```

If `python` is not available on your system, try `py` on Windows:

```powershell
py -m pip install -r requirements.txt
```

## Usage

Run the app:

```bash
python image_shrinker.py
```

On Windows, this also works if the Python launcher is installed:

```powershell
py image_shrinker.py
```

Then:

1. Choose **Folder** or **Single file**.
2. Click **Browse** and choose the folder or image file you want to process.
3. Enter the maximum file size in KB.
4. Leave **Overwrite originals** checked to shrink files in place, or uncheck it to save resized copies.
5. If saving copies, enter the text to append to each resized file name. The default is `_shrunk`, so `photo.jpg` becomes `photo_shrunk.jpg`.
6. For folder processing, leave **Resize subfolders** checked to process nested folders, or uncheck it to process only the selected folder.
7. Click **Start Processing**.
8. Review the log for scanned files, resized files, and any errors.

## Important Notes

imgshrink overwrites images in place by default. Make a backup before running it on files you cannot replace, or uncheck **Overwrite originals** to save resized copies next to the source images.

When saving copies, imgshrink avoids replacing existing files by adding a number if needed. For example, if `photo_shrunk.jpg` already exists, it will try `photo_shrunk_1.jpg`.

The target size is best effort. Some images may not be reducible below the selected size without becoming too small, especially tiny files, transparent PNGs, or images that are already highly compressed.

## How It Works

For images above the requested size, imgshrink saves an optimized version to memory and checks the result before writing it back to disk. For JPG and WebP files, it first reduces quality down to a practical limit, then scales dimensions down gradually. PNG files are optimized and resized as needed.

## Supported Formats

| Format | Notes |
| --- | --- |
| `.jpg`, `.jpeg` | Quality reduction and resizing |
| `.png` | Optimization and resizing |
| `.webp` | Quality reduction and resizing |
| `.bmp` | Basic fallback handling |

## Development

This project is intentionally lightweight: one Python script plus Pillow. To work on it locally, create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Run the app from the project root:

```bash
python image_shrinker.py
```

## License

No license has been selected yet. If you plan to share or accept contributions, add a license file that matches how you want others to use the project.
