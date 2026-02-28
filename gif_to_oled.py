#!/usr/bin/env python3
"""
GIF to OLED C Array Converter
Converts GIF files to 1-bit monochrome C arrays for OLED displays
"""

import os
import sys
from PIL import Image
import numpy as np
from pathlib import Path


class GifToOledConverter:

    def __init__(self, gif_path, width=128, height=64, dither=True):
        """
        Initialize the converter
        
        Args:
            gif_path: Path to the input GIF file
            width: Target width for OLED display
            height: Target height for OLED display
            dither: Whether to use dithering for better quality
        """
        self.gif_path = gif_path
        self.target_width = width
        self.target_height = height
        self.dither = dither
        self.frames = []
        self.frame_duration = []

    def load_gif(self):
        """Load GIF file and extract all frames"""
        try:
            gif = Image.open(self.gif_path)
            print(f"Loading GIF: {self.gif_path}")
            print(f"Original size: {gif.width}x{gif.height}")

            frame_count = 0
            while True:
                try:
                    # Get frame duration (default 100ms if not specified)
                    duration = gif.info.get('duration', 100)
                    self.frame_duration.append(duration)

                    # Convert frame to RGB
                    frame = gif.convert('RGB')

                    # Resize frame to target dimensions
                    # Use LANCZOS resampling (compatible with older Pillow versions)
                    try:
                        frame = frame.resize(
                            (self.target_width, self.target_height),
                            Image.Resampling.LANCZOS)
                    except AttributeError:
                        # Fallback for older Pillow versions
                        frame = frame.resize(
                            (self.target_width, self.target_height),
                            Image.LANCZOS)

                    self.frames.append(frame)
                    frame_count += 1

                    gif.seek(frame_count)
                except EOFError:
                    break

            print(f"Extracted {frame_count} frames")
            return True

        except Exception as e:
            print(f"Error loading GIF: {e}")
            return False

    def convert_frame_to_monochrome(self, frame):
        """
        Convert a frame to 1-bit monochrome
        
        Args:
            frame: PIL Image object
            
        Returns:
            numpy array of 1-bit monochrome image
        """
        # Convert to grayscale
        gray = frame.convert('L')

        if self.dither:
            # Apply Floyd-Steinberg dithering for better quality
            try:
                # Newer Pillow versions (>=9.1.0)
                gray = gray.convert('1', dither=Image.Dither.FLOYDSTEINBERG)
            except AttributeError:
                # Older Pillow versions - use positional argument
                # dither=1 is FLOYDSTEINBERG
                gray = gray.convert('1', dither=1)
        else:
            # Simple threshold at 128
            gray = gray.point(lambda x: 0 if x < 128 else 255, '1')

        # Convert to numpy array
        mono_array = np.array(gray)

        return mono_array

    def frame_to_c_array(self, frame_data, frame_num):
        """
        Convert a monochrome frame to C array format
        Uses horizontal byte packing (8 pixels per byte)
        
        Args:
            frame_data: numpy array of monochrome image
            frame_num: frame number for naming
            
        Returns:
            C code string for the frame
        """
        height, width = frame_data.shape

        # Calculate bytes needed (8 pixels per byte)
        bytes_per_row = (width + 7) // 8
        total_bytes = height * bytes_per_row

        # Pack bits into bytes
        c_array = []
        c_array.append(f"// Frame {frame_num} - {width}x{height}")
        c_array.append(
            f"static const unsigned char frame_{frame_num}[FRAME_BYTES] PROGMEM = {{"
        )

        byte_data = []
        for y in range(height):
            for x_start in range(0, width, 8):
                byte_val = 0
                for bit in range(8):
                    x = x_start + bit
                    if x < width:
                        # PIL gives 0 for black (set), 255 for white (unset)
                        # OLED typically uses 1 for on, 0 for off
                        if frame_data[y, x] == 0:  # Black pixel
                            byte_val |= (1 << (7 - bit))

                byte_data.append(byte_val)

        # Format as hex bytes (16 bytes per line)
        for i, byte_val in enumerate(byte_data):
            if i % 16 == 0:
                c_array.append("    ")
            c_array[-1] += f"0x{byte_val:02X}"
            if i < len(byte_data) - 1:
                c_array[-1] += ", "

        c_array.append("\n};")
        c_array.append("")

        return "\n".join(c_array)

    def generate_c_code(self):
        """Generate complete C code for all frames"""
        c_code = []

        # Header
        c_code.append("#pragma once")
        c_code.append("#include <pgmspace.h>")
        c_code.append("")

        # Constants
        c_code.append("// ===== FRAME SIZE =====")
        c_code.append(f"#define FRAME_COUNT {len(self.frames)}")
        c_code.append(f"#define FRAME_WIDTH {self.target_width}")
        c_code.append(f"#define FRAME_HEIGHT {self.target_height}")
        c_code.append(
            f"#define FRAME_BYTES {(self.target_width + 7) // 8 * self.target_height}"
        )
        c_code.append("")

        # Convert all frames to monochrome and generate C arrays
        frame_arrays = []
        for i, frame in enumerate(self.frames):
            print(f"Converting frame {i+1}/{len(self.frames)}...")
            mono_frame = self.convert_frame_to_monochrome(frame)
            frame_c_code = self.frame_to_c_array(mono_frame, i)
            frame_arrays.append(frame_c_code)

        c_code.extend(frame_arrays)

        # Generate frame array and timing array
        c_code.append("// Array of frame pointers")
        c_code.append(
            f"static const unsigned char* const frames[FRAME_COUNT] PROGMEM = {{"
        )
        for i in range(len(self.frames)):
            c_code.append(f"    frame_{i},")
        c_code.append("};")
        c_code.append("")

        # Frame durations in milliseconds
        c_code.append("// Frame durations in milliseconds")
        c_code.append(
            f"static const unsigned int frame_durations[FRAME_COUNT] PROGMEM = {{"
        )
        for i, duration in enumerate(self.frame_duration):
            c_code.append(f"    {duration},")
        c_code.append("};")
        c_code.append("")

        return "\n".join(c_code)

    def save_c_header(self, output_path=None):
        """Save the generated C code to a file"""
        if output_path is None:
            base_name = Path(self.gif_path).stem
            output_path = f"{base_name}_animation.h"

        c_code = self.generate_c_code()

        with open(output_path, 'w') as f:
            f.write(c_code)

        print(f"\nC header file saved to: {output_path}")
        return output_path

    def save_preview_frames(self, output_dir="preview_frames"):
        """Save frame previews as PNG files (for verification)"""
        os.makedirs(output_dir, exist_ok=True)

        for i, frame in enumerate(self.frames):
            mono_frame = self.convert_frame_to_monochrome(frame)
            # Convert back to PIL for saving
            img = Image.fromarray((mono_frame * 255).astype(np.uint8),
                                  mode='L')
            preview_path = os.path.join(output_dir, f"frame_{i:03d}.png")
            img.save(preview_path)

        print(f"Preview frames saved to: {output_dir}/")


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print(
            "Usage: python gif_to_oled.py <gif_file> [width] [height] [--no-dither]"
        )
        print("Example: python gif_to_oled.py animation.gif 128 64")
        sys.exit(1)

    gif_file = sys.argv[1]
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 128
    height = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    dither = "--no-dither" not in sys.argv

    if not os.path.exists(gif_file):
        print(f"Error: GIF file not found: {gif_file}")
        sys.exit(1)

    # Create converter
    converter = GifToOledConverter(gif_file,
                                   width=width,
                                   height=height,
                                   dither=dither)

    # Process GIF
    if not converter.load_gif():
        sys.exit(1)

    # Save C header file
    converter.save_c_header()

    # Save preview frames for verification
    # converter.save_preview_frames()

    print("Conversion complete!")


if __name__ == "__main__":
    main()
