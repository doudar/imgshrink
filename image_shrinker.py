import os
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import threading
from PIL import Image
import io

class ImageShrinkerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Shrinker")
        self.root.geometry("600x550")

        # Configuration Variables
        self.target_path = tk.StringVar()
        self.target_type = tk.StringVar(value="folder")
        self.max_size_kb = tk.IntVar(value=50)
        self.in_place = tk.BooleanVar(value=True)
        self.append_text = tk.StringVar(value="_shrunk")
        self.recursive = tk.BooleanVar(value=True)
        self.is_processing = False
        self.supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')

        self.setup_ui()

    def setup_ui(self):
        tk.Label(
            self.root,
            text="Shrink images to a target file size by overwriting originals or saving resized copies.",
            wraplength=560,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, padx=10, pady=(10, 0))

        # Target Selection
        frame_target_type = tk.Frame(self.root)
        frame_target_type.pack(fill=tk.X, padx=10, pady=(10, 0))

        tk.Label(frame_target_type, text="Target Type:").pack(side=tk.LEFT)
        tk.Radiobutton(
            frame_target_type,
            text="Folder",
            variable=self.target_type,
            value="folder",
            command=self.on_target_type_change,
        ).pack(side=tk.LEFT, padx=(8, 0))
        tk.Radiobutton(
            frame_target_type,
            text="Single file",
            variable=self.target_type,
            value="file",
            command=self.on_target_type_change,
        ).pack(side=tk.LEFT, padx=(8, 0))

        frame_folder = tk.Frame(self.root, pady=10)
        frame_folder.pack(fill=tk.X, padx=10)
        
        self.target_label = tk.Label(frame_folder, text="Target Folder:")
        self.target_label.pack(side=tk.LEFT)
        tk.Entry(frame_folder, textvariable=self.target_path, width=40).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_folder, text="Browse", command=self.browse_target).pack(side=tk.LEFT)

        # Settings
        frame_settings = tk.Frame(self.root, pady=10)
        frame_settings.pack(fill=tk.X, padx=10)

        tk.Label(frame_settings, text="Max File Size (KB):").pack(side=tk.LEFT)
        tk.Entry(frame_settings, textvariable=self.max_size_kb, width=10).pack(side=tk.LEFT, padx=5)

        # Output Settings
        frame_output = tk.Frame(self.root, pady=5)
        frame_output.pack(fill=tk.X, padx=10)

        tk.Checkbutton(
            frame_output,
            text="Overwrite originals",
            variable=self.in_place,
            command=self.toggle_append_field,
        ).pack(side=tk.LEFT)

        tk.Label(frame_output, text="Append when saving copies:").pack(side=tk.LEFT, padx=(15, 5))
        self.append_entry = tk.Entry(frame_output, textvariable=self.append_text, width=16, state=tk.DISABLED)
        self.append_entry.pack(side=tk.LEFT)

        tk.Label(
            self.root,
            text="Checked: resize original files. Unchecked: keep originals and save resized copies using the appended text.",
            fg="#555555",
            wraplength=560,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, padx=10)

        # Scan Settings
        frame_scan = tk.Frame(self.root, pady=5)
        frame_scan.pack(fill=tk.X, padx=10)

        self.recursive_checkbutton = tk.Checkbutton(frame_scan, text="Resize subfolders", variable=self.recursive)
        self.recursive_checkbutton.pack(side=tk.LEFT)

        tk.Label(
            self.root,
            text="Checked: include images inside subfolders. Unchecked: only resize images directly in the selected folder.",
            fg="#555555",
            wraplength=560,
            justify=tk.LEFT,
        ).pack(anchor=tk.W, padx=10)

        # Action (Start Button)
        self.btn_start = tk.Button(self.root, text="Start Processing", command=self.start_processing_thread, bg="#dddddd")
        self.btn_start.pack(pady=10)

        # Log Area
        tk.Label(self.root, text="Log:").pack(anchor=tk.W, padx=10)
        self.log_area = scrolledtext.ScrolledText(self.root, height=15)
        self.log_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def browse_target(self):
        if self.target_type.get() == "file":
            file_path = filedialog.askopenfilename(
                filetypes=[
                    ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                    ("All files", "*.*"),
                ]
            )
            if file_path:
                self.target_path.set(file_path)
        else:
            folder = filedialog.askdirectory()
            if folder:
                self.target_path.set(folder)

    def on_target_type_change(self):
        is_file = self.target_type.get() == "file"
        self.target_path.set("")
        self.target_label.config(text="Target File:" if is_file else "Target Folder:")
        self.recursive_checkbutton.config(state=tk.DISABLED if is_file else tk.NORMAL)

    def toggle_append_field(self):
        state = tk.DISABLED if self.in_place.get() else tk.NORMAL
        self.append_entry.config(state=state)

    def log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)

    def start_processing_thread(self):
        if self.is_processing:
            return
        
        target_path = self.target_path.get()
        target_type = self.target_type.get()

        if target_type == "file":
            if not target_path or not os.path.isfile(target_path):
                messagebox.showerror("Error", "Please select a valid image file.")
                return
            if not target_path.lower().endswith(self.supported_formats):
                messagebox.showerror("Error", "Please select a supported image file.")
                return
        elif not target_path or not os.path.isdir(target_path):
            messagebox.showerror("Error", "Please select a valid folder.")
            return

        try:
            max_kb = self.max_size_kb.get()
            if max_kb <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive number for Max Size.")
            return

        in_place = self.in_place.get()
        append_text = self.append_text.get().strip()
        if not in_place:
            if not append_text:
                messagebox.showerror("Error", "Please enter text to append when saving copies.")
                return
            if any(separator in append_text for separator in (os.sep, os.altsep) if separator):
                messagebox.showerror("Error", "Append text cannot contain path separators.")
                return

        recursive = self.recursive.get()

        self.is_processing = True
        self.btn_start.config(state=tk.DISABLED, text="Processing...")
        self.log_area.delete('1.0', tk.END)
        
        # Start thread
        thread = threading.Thread(target=self.process_images, args=(target_path, target_type, max_kb, in_place, append_text, recursive))
        thread.daemon = True
        thread.start()

    def process_images(self, target_path, target_type, max_kb, in_place, append_text, recursive):
        target_bytes = max_kb * 1024
        
        count_processed = 0
        count_resized = 0
        count_errors = 0

        self.log(f"Starting scan in: {target_path}")
        self.log(f"Target size: {max_kb} KB")
        self.log(f"Mode: {'overwrite originals' if in_place else 'save copies'}")

        if target_type == "file":
            count_processed, count_resized, count_errors = self.process_image_file(
                target_path,
                os.path.dirname(target_path),
                target_bytes,
                in_place,
                append_text,
            )
        else:
            self.log(f"Resize subfolders: {'yes' if recursive else 'no'}")

            for root_dir, dirs, files in self.iter_image_folders(target_path, recursive):
                for file in files:
                    if file.lower().endswith(self.supported_formats):
                        file_path = os.path.join(root_dir, file)
                        processed, resized, errors = self.process_image_file(
                            file_path,
                            target_path,
                            target_bytes,
                            in_place,
                            append_text,
                            skip_appended_copies=True,
                        )
                        count_processed += processed
                        count_resized += resized
                        count_errors += errors

        self.log("-" * 30)
        self.log(f"Completed.\nScanned: {count_processed}\nResized: {count_resized}\nErrors: {count_errors}")
        
        self.root.after(0, self.reset_ui)

    def process_image_file(self, file_path, base_folder, target_bytes, in_place, append_text, skip_appended_copies=False):
        file_name = os.path.basename(file_path)

        try:
            if skip_appended_copies and not in_place and self.has_append_text(file_path, append_text):
                return 0, 0, 0

            file_size = os.path.getsize(file_path)
            count_processed = 1
            count_resized = 0
            
            if file_size > target_bytes:
                self.log(f"Resizing: {file_name} ({file_size/1024:.1f} KB)...")
                output_path = file_path if in_place else self.get_copy_path(file_path, append_text)
                if self.shrink_image(file_path, target_bytes, output_path):
                    count_resized = 1
                    current_size = os.path.getsize(output_path)
                    relative_output = os.path.relpath(output_path, base_folder)
                    self.log(f"  -> Done. Saved: {relative_output} ({current_size/1024:.1f} KB)")
                else:
                    self.log(f"  -> Could not reduce below target.")

            return count_processed, count_resized, 0
                            
        except Exception as e:
            self.log(f"Error processing {file_name}: {str(e)}")
            return 0, 0, 1

    def iter_image_folders(self, folder, recursive):
        if recursive:
            yield from os.walk(folder)
        else:
            files = next(os.walk(folder))[2]
            yield folder, [], files

    def has_append_text(self, file_path, append_text):
        name, _ = os.path.splitext(os.path.basename(file_path))
        return name.endswith(append_text)

    def get_copy_path(self, file_path, append_text):
        folder = os.path.dirname(file_path)
        name, extension = os.path.splitext(os.path.basename(file_path))
        output_path = os.path.join(folder, f"{name}{append_text}{extension}")
        counter = 1

        while os.path.exists(output_path):
            output_path = os.path.join(folder, f"{name}{append_text}_{counter}{extension}")
            counter += 1

        return output_path

    def reset_ui(self):
        self.is_processing = False
        self.btn_start.config(state=tk.NORMAL, text="Start Processing")
        messagebox.showinfo("Done", "Image processing complete!")

    def shrink_image(self, file_path, target_bytes, output_path):
        """
        Attempts to shrink the image at file_path to be under target_bytes.
        Returns True if successful, False otherwise.
        """
        try:
            img = Image.open(file_path)
            
            # Preserve orientation from EXIF tags if present (common in phone photos)
            # This handles the case where opening and saving strips EXIF logic often
            try:
                exif = img._getexif()
                if exif:
                    from PIL import ExifTags
                    for orientation in ExifTags.TAGS.keys():
                        if ExifTags.TAGS[orientation] == 'Orientation':
                            break
                    
                    if exif.get(orientation) == 3:
                        img = img.rotate(180, expand=True)
                    elif exif.get(orientation) == 6:
                        img = img.rotate(270, expand=True)
                    elif exif.get(orientation) == 8:
                        img = img.rotate(90, expand=True)
            except (AttributeError, KeyError, IndexError, ImportError):
                pass
            
            # Remove alpha channel for JPEGs if necessary (convert PNG with transparency to RGB if saving as JPG)
            # But here we are overwriting, so we keep format. 
            # If PNG has alpha and we want to keep it PNG, we don't convert to RGB.
            
            format_ext = os.path.splitext(file_path)[1].lower()
            img_format = img.format

            # Strategy:
            # 1. Reduce Dimensions iteratively until it fits
            # We use a Binary Search approach or simple step-down for dimensions would be safer to hit target
            
            # To avoid infinite loops, we set a limit on minimum dimension
            min_dimension = 100
            
            quality = 95 # Start high
            scale = 1.0
            
            # Loop
            while True:
                # First check if just lowering quality helps (only for JPG/WEBP)
                # But strict size limits usually require resizing
                
                # Check current estimated size in memory
                buffer = io.BytesIO()
                
                # Resize if scale < 1.0
                if scale < 1.0:
                    new_width = int(img.width * scale)
                    new_height = int(img.height * scale)
                    if new_width < min_dimension or new_height < min_dimension:
                        # Cannot resize further
                        break
                    resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                else:
                    resized_img = img

                # Save to buffer to check size
                # For PNG, quality param is ignored or different. optimize=True helps.
                if format_ext in ['.jpg', '.jpeg']:
                    resized_img.save(buffer, format='JPEG', quality=quality, optimize=True)
                elif format_ext == '.png':
                    resized_img.save(buffer, format='PNG', optimize=True)
                elif format_ext == '.webp':
                    resized_img.save(buffer, format='WEBP', quality=quality)
                else:
                    # Fallback for BMP etc
                    resized_img.save(buffer, format=img_format if img_format else 'JPEG')

                size = buffer.tell()
                
                if size <= target_bytes:
                    # Found a valid size!
                    # Write to disk
                    with open(output_path, "wb") as f:
                        f.write(buffer.getvalue())
                    return True
                
                # If not small enough, reduce parameters
                # If JPG, try reducing quality first down to a limit (e.g. 70), then resize
                if format_ext in ['.jpg', '.jpeg', '.webp'] and quality > 70:
                    quality -= 10
                else:
                    # Reduce scale
                    scale *= 0.9

        except Exception as e:
            print(f"Failed to resize {file_path}: {e}")
            return False
        
        return False

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageShrinkerApp(root)
    root.mainloop()
