#!/usr/bin/env python3
"""
Example usage of the GIF to OLED converter
Demonstrates how to use the converter programmatically
"""

from gif_to_oled import GifToOledConverter
import os


def example_basic():
    """Basic example - convert a GIF with default settings"""
    gif_path = "animation.gif"
    
    if not os.path.exists(gif_path):
        print(f"Please provide a GIF file named '{gif_path}'")
        return
    
    converter = GifToOledConverter(gif_path)
    converter.load_gif()
    converter.save_c_header()
    converter.save_preview_frames()


def example_custom_resolution():
    """Example with custom resolution"""
    gif_path = "animation.gif"
    
    if not os.path.exists(gif_path):
        print(f"Please provide a GIF file named '{gif_path}'")
        return
    
    # Convert to 96x32 for smaller displays
    converter = GifToOledConverter(gif_path, width=96, height=32)
    converter.load_gif()
    converter.save_c_header("custom_animation.h")
    converter.save_preview_frames("preview_96x32")


def example_no_dither():
    """Example without dithering for simpler images"""
    gif_path = "animation.gif"
    
    if not os.path.exists(gif_path):
        print(f"Please provide a GIF file named '{gif_path}'")
        return
    
    # Simple threshold without dithering
    converter = GifToOledConverter(gif_path, dither=False)
    converter.load_gif()
    converter.save_c_header("simple_animation.h")


def example_full_workflow():
    """Full example with all options"""
    gif_path = "animation.gif"
    
    if not os.path.exists(gif_path):
        print(f"Please provide a GIF file named '{gif_path}'")
        return
    
    print("Starting GIF to OLED conversion...")
    print("-" * 50)
    
    # Create converter for SSD1306 128x64 display
    converter = GifToOledConverter(
        gif_path,
        width=128,
        height=64,
        dither=True
    )
    
    # Load the GIF
    print("Step 1: Loading GIF file...")
    if not converter.load_gif():
        print("Failed to load GIF!")
        return
    
    # Generate C code
    print("\nStep 2: Converting frames to monochrome...")
    c_code = converter.generate_c_code()
    
    # Save the header file
    print("\nStep 3: Saving C header file...")
    header_file = converter.save_c_header("my_animation.h")
    
    # Create preview images
    print("\nStep 4: Creating preview frames...")
    converter.save_preview_frames("my_animation_preview")
    
    print("\n" + "-" * 50)
    print("Conversion complete!")
    print(f"C code file: {header_file}")
    print("Preview frames: my_animation_preview/")
    print("\nYou can now use the C code in your Arduino project!")


if __name__ == "__main__":
    print("GIF to OLED Converter - Example Usage")
    print("=" * 50)
    print("\nBefore running, make sure you have a GIF file ready!")
    print("\nAvailable examples:")
    print("1. basic() - Convert with default settings (128x64)")
    print("2. custom_resolution() - Convert to 96x32")
    print("3. no_dither() - Simple threshold conversion")
    print("4. full_workflow() - Complete example with all steps")
    print("\nTo run an example, edit this file and call the function.")
    print("\nOr use the command line:")
    print("  python gif_to_oled.py animation.gif")
    print("  python gif_to_oled.py animation.gif 128 64")
    print("=" * 50)
    
    # Uncomment the example you want to run:
    # example_basic()
    # example_custom_resolution()
    # example_no_dither()
    # example_full_workflow()
