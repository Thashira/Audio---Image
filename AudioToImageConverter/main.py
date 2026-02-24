import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
import numpy as np
import math
import os
import struct
import re

class AudioImageConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio <-> Image Converter")
        self.root.geometry("480x420")
        self.root.configure(padx=20, pady=20)
        
        # Style
        style = ttk.Style()
        style.configure("TButton", font=("Helvetica", 11), padding=10)
        
        # Title
        title_label = ttk.Label(root, text="🎵 Audio ⇄ Image 🖼️", font=("Helvetica", 18, "bold"))
        title_label.pack(pady=(0, 10))
        
        desc_label = ttk.Label(
            root, 
            text="Convert your songs into lossless PNG images and back.\nNote: Image must not be compressed (e.g. sent via WhatsApp)\nto be successfully converted back into audio.",
            justify="center",
            foreground="#555555"
        )
        desc_label.pack(pady=(0, 20))
        
        # Buttons
        btn_audio_to_img = ttk.Button(root, text="Convert Song to Image (New Image)", command=self.audio_to_image_ui)
        btn_audio_to_img.pack(fill='x', pady=5)
        
        btn_embed_audio = ttk.Button(root, text="Embed Song into Existing Image", command=self.embed_audio_ui)
        btn_embed_audio.pack(fill='x', pady=5)
        
        btn_img_to_audio = ttk.Button(root, text="Convert Image to Song", command=self.image_to_audio_ui)
        btn_img_to_audio.pack(fill='x', pady=5)
        
        btn_extract_audio = ttk.Button(root, text="Extract Song from Existing Image", command=self.extract_audio_ui)
        btn_extract_audio.pack(fill='x', pady=5)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_label = ttk.Label(root, textvariable=self.status_var, font=("Helvetica", 9), foreground="gray")
        status_label.pack(side='bottom', pady=10)

    def audio_to_image_ui(self):
        audio_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[("Audio Files", "*.mp3 *.wav *.flac *.ogg *.m4a"), ("All Files", "*.*")]
        )
        if not audio_path:
            return
        
        output_image_path = filedialog.asksaveasfilename(
            title="Save Image As",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")]
        )
        if not output_image_path:
            return
            
        self.status_var.set("Processing: Converting Audio to Image...")
        self.root.update()
        
        try:
            self.audio_to_image(audio_path, output_image_path)
            messagebox.showinfo("Success", f"Successfully encoded audio into image:\n{output_image_path}")
            self.status_var.set("Ready")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
            self.status_var.set("Error occurred")

    def embed_audio_ui(self):
        audio_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[("Audio Files", "*.mp3 *.wav *.flac *.ogg *.m4a"), ("All Files", "*.*")]
        )
        if not audio_path:
            return
            
        cover_image_path = filedialog.askopenfilename(
            title="Select Cover Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp"), ("All Files", "*.*")]
        )
        if not cover_image_path:
            return
            
        output_image_path = filedialog.asksaveasfilename(
            title="Save Image As",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")]
        )
        if not output_image_path:
            return
            
        self.status_var.set("Processing: Embedding Audio into Image...")
        self.root.update()
        
        try:
            generated_images = self.embed_audio_to_image(audio_path, cover_image_path, output_image_path)
            if len(generated_images) == 1:
                msg = f"Successfully embedded audio into image:\n{generated_images[0]}"
            else:
                msg = f"Audio was too large for a single image, so it was split across {len(generated_images)} files starting with:\n{generated_images[0]}"
            messagebox.showinfo("Success", msg)
            self.status_var.set("Ready")
        except ValueError as ve:
            messagebox.showerror("Error", str(ve))
            self.status_var.set("Error occurred")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
            self.status_var.set("Error occurred")

    def extract_audio_ui(self):
        image_path = filedialog.askopenfilename(
            title="Select Stego Image File",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")]
        )
        if not image_path:
            return
            
        output_audio_dir = filedialog.askdirectory(title="Select Destination Folder for Audio")
        if not output_audio_dir:
            return
            
        self.status_var.set("Processing: Extracting Audio from Stego Image...")
        self.root.update()
        
        try:
            output_path = self.extract_audio_from_image(image_path, output_audio_dir)
            messagebox.showinfo("Success", f"Successfully extracted audio to:\n{output_path}\n\nYou can now play your song!")
            self.status_var.set("Ready")
        except Exception as e:
            messagebox.showerror(
                "Error", 
                f"An error occurred:\n{str(e)}\n\nMake sure this image contains embedded audio. If it was split across multiple images, ensure you selected the first image and all other parts are in the same folder."
            )
            self.status_var.set("Error occurred")

    def image_to_audio_ui(self):
        image_path = filedialog.askopenfilename(
            title="Select Encoded Image File",
            filetypes=[("PNG Image", "*.png")]
        )
        if not image_path:
            return
            
        output_audio_dir = filedialog.askdirectory(title="Select Destination Folder for Audio")
        if not output_audio_dir:
            return
            
        self.status_var.set("Processing: Extracting Audio from Image...")
        self.root.update()
        
        try:
            output_path = self.image_to_audio(image_path, output_audio_dir)
            messagebox.showinfo("Success", f"Successfully recovered audio to:\n{output_path}\n\nYou can now play your song!")
            self.status_var.set("Ready")
        except Exception as e:
            messagebox.showerror(
                "Error", 
                f"An error occurred:\n{str(e)}\n\nMake sure this image was created by this software and was not compressed by social media or messaging platforms."
            )
            self.status_var.set("Error occurred")

    def audio_to_image(self, audio_path, output_image_path):
        # Read the raw binary data of the audio file
        with open(audio_path, 'rb') as f:
            audio_bytes = f.read()
        
        ext = os.path.splitext(audio_path)[1].encode('utf-8')
        ext_len = len(ext)
        file_size = len(audio_bytes)
        
        # Create a header so we know exactly how to decode it later
        # Format: 4 bytes (audio file size), 1 byte (extension length), N bytes (extension string)
        header = struct.pack(f'>IB{ext_len}s', file_size, ext_len, ext)
        
        total_bytes = header + audio_bytes
        
        # Each pixel holds 3 bytes (R, G, B channels)
        num_pixels = math.ceil(len(total_bytes) / 3)
        
        # Create a squarish image layout
        width = math.ceil(math.sqrt(num_pixels))
        height = math.ceil(num_pixels / width)
        
        padded_size = width * height * 3
        # Pad with zeros to fill up the required rectangular image shape perfectly
        padding = b'\x00' * (padded_size - len(total_bytes))
        
        final_bytes = total_bytes + padding
        
        # Convert to numpy array and reshape into an image format (Height, Width, 3 Color Channels)
        img_array = np.frombuffer(final_bytes, dtype=np.uint8).reshape((height, width, 3))
        img = Image.fromarray(img_array, 'RGB')
        
        # PNG is mandatory because it uses lossless compression (no data is altered)
        img.save(output_image_path, 'PNG')

    def image_to_audio(self, image_path, output_audio_dir):
        # Open image and ensure it's in RGB format
        img = Image.open(image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
            
        img_array = np.array(img)
        
        # Flatten image back to raw bytes
        flat_bytes = img_array.tobytes()
        
        # Extract the header
        file_size, ext_len = struct.unpack('>IB', flat_bytes[:5])
        ext = struct.unpack(f'>{ext_len}s', flat_bytes[5:5+ext_len])[0].decode('utf-8')
        
        # Extract exact original audio binary data based on the file_size
        audio_bytes = flat_bytes[5+ext_len:5+ext_len+file_size]
        
        # Prevent overriding existing files
        base_name = "recovered_song"
        output_path = os.path.join(output_audio_dir, f"{base_name}{ext}")
        counter = 1
        while os.path.exists(output_path):
            output_path = os.path.join(output_audio_dir, f"{base_name}_{counter}{ext}")
            counter += 1
            
        # Save exact recovered audio data
        with open(output_path, 'wb') as f:
            f.write(audio_bytes)
            
        return output_path

    def embed_audio_to_image(self, audio_path, cover_image_path, output_image_path):
        # Read the raw binary data of the audio file
        with open(audio_path, 'rb') as f:
            audio_bytes = f.read()
        
        ext = os.path.splitext(audio_path)[1].encode('utf-8')
        ext_len = len(ext)
        file_size = len(audio_bytes)
        
        # Header: 4 bytes (audio file size), 1 byte (extension length), N bytes (extension string)
        header = struct.pack(f'>IB{ext_len}s', file_size, ext_len, ext)
        total_bytes = header + audio_bytes
        
        # Convert total config bytes into array of bits
        bits = np.unpackbits(np.frombuffer(total_bytes, dtype=np.uint8))
        num_bits = len(bits)
        
        # Open cover image
        img = Image.open(cover_image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        img_array = np.array(img)
        flat_img = img_array.flatten()
        capacity = len(flat_img)
        
        num_images_needed = math.ceil(num_bits / capacity)
        base_output, ext_out = os.path.splitext(output_image_path)
        
        generated_images = []
        
        for i in range(num_images_needed):
            start_idx = i * capacity
            end_idx = min((i + 1) * capacity, num_bits)
            chunk_bits = bits[start_idx:end_idx]
            
            chunk_flat_img = flat_img.copy()
            # Embed bits into the LSBs of the image pixels
            # 254 in binary is 11111110, which clears the last bit securely for uint8
            chunk_flat_img[:len(chunk_bits)] = (chunk_flat_img[:len(chunk_bits)] & 254) | chunk_bits
            
            # Reshape and save
            stego_img_array = chunk_flat_img.reshape(img_array.shape)
            stego_img = Image.fromarray(stego_img_array, 'RGB')
            
            if num_images_needed == 1:
                out_path = output_image_path
            else:
                out_path = f"{base_output}_{i+1}{ext_out}"
                
            stego_img.save(out_path, 'PNG')
            generated_images.append(out_path)
            
        return generated_images

    def extract_audio_from_image(self, image_path, output_audio_dir):
        # Open first image
        img = Image.open(image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
            
        img_array = np.array(img)
        flat_img = img_array.flatten()
        
        # Extract LSBs from the flattened image
        extracted_bits = flat_img & 1
        
        if len(extracted_bits) < 40:
            raise ValueError("Image is too small to even contain a valid header.")
            
        # Extract the header to know total required bits
        header_bytes = np.packbits(extracted_bits[:40]).tobytes()
        try:
            file_size, ext_len = struct.unpack('>IB', header_bytes[:5])
        except struct.error:
            raise ValueError("Failed to extract header. The image might not contain valid embedded audio.")
            
        total_bytes_needed = 5 + ext_len + file_size
        total_bits_needed = total_bytes_needed * 8
        
        all_bits = [extracted_bits]
        bits_collected = len(extracted_bits)
        
        # If we need more bits than the first image provided, search for subsequent parts
        if bits_collected < total_bits_needed:
            base_dir = os.path.dirname(image_path)
            base_name = os.path.basename(image_path)
            name, ext = os.path.splitext(base_name)
            
            match = re.search(r'(_\d+)$', name)
            if match:
                prefix = name[:-len(match.group(1))]
                current_idx = int(match.group(1)[1:])
            else:
                prefix = name
                current_idx = 1
                
            while bits_collected < total_bits_needed:
                current_idx += 1
                next_img_name = f"{prefix}_{current_idx}{ext}"
                next_img_path = os.path.join(base_dir, next_img_name)
                
                if not os.path.exists(next_img_path):
                    raise FileNotFoundError(f"Missing subsequent part image: '{next_img_name}'. Required to complete extraction of the large audio file.")
                    
                next_img = Image.open(next_img_path)
                if next_img.mode != 'RGB':
                    next_img = next_img.convert('RGB')
                    
                next_flat_img = np.array(next_img).flatten()
                next_bits = next_flat_img & 1
                
                all_bits.append(next_bits)
                bits_collected += len(next_bits)
        
        # Pack bits into bytes
        final_bits = np.concatenate(all_bits)[:total_bits_needed]
        extracted_bytes = np.packbits(final_bits).tobytes()
        
        # Parse exact audio data
        header_size = 5 + ext_len
        actual_ext = struct.unpack(f'>{ext_len}s', extracted_bytes[5:5+ext_len])[0].decode('utf-8')
        audio_bytes = extracted_bytes[header_size:header_size+file_size]
        
        # Prevent overriding existing files
        out_base_name = "extracted_song"
        output_path = os.path.join(output_audio_dir, f"{out_base_name}{actual_ext}")
        counter = 1
        while os.path.exists(output_path):
            output_path = os.path.join(output_audio_dir, f"{out_base_name}_{counter}{actual_ext}")
            counter += 1
            
        # Save exact recovered audio data
        with open(output_path, 'wb') as f:
            f.write(audio_bytes)
            
        return output_path

if __name__ == "__main__":
    root = tk.Tk()
    app = AudioImageConverterApp(root)
    root.mainloop()
