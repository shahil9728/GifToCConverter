# EZGifConverter - GIF to OLED C Array

A Python script that converts animated GIF files into 1-bit monochrome C arrays suitable for OLED displays.

## Features

- **GIF Frame Extraction**: Automatically extracts all frames from GIF files
- **Monochrome Conversion**: Converts frames to 1-bit monochrome using Floyd-Steinberg dithering
- **C Code Generation**: Creates ready-to-use C header files with frame data and timing information
- **Resizing**: Automatically resizes frames to your target OLED resolution
- **Preview**: Saves PNG preview images of each frame for verification
- **Frame Timing**: Preserves original GIF frame durations

## Requirements

```bash
pip install Pillow numpy
```

## Usage

### Basic Usage

```bash
python gif_to_oled.py animation.gif
```

This will create:
- `animation_animation.h` - C header file with all frame data
- `preview_frames/` - Folder with PNG previews of each frame

### Custom Resolution

```bash
python gif_to_oled.py animation.gif 128 64
```

Converts to 128x64 resolution (common for small OLED displays)

### Disable Dithering

```bash
python gif_to_oled.py animation.gif 128 64 --no-dither
```

## Generated C Code

The script generates a header file containing:

1. **Frame Arrays**: Monochrome bitmap data for each frame
2. **Frame Pointers**: Array of pointers to frame data
3. **Duration Array**: Timing for each frame in milliseconds
4. **Constants**: Width, height, and frame information
5. **Display Function**: Utility function to display frames

### Example Generated Code Structure

```c
#define FRAME_COUNT 10
#define FRAME_WIDTH 128
#define FRAME_HEIGHT 64
#define FRAME_BYTES 1024

static const unsigned char frame_0[1024] PROGMEM = {
    0xFF, 0xFF, 0x00, 0x81, ...
};

static const unsigned char* const frames[10] PROGMEM = {
    frame_0, frame_1, frame_2, ...
};

static const unsigned int frame_durations[10] PROGMEM = {
    100, 100, 100, ...
};

void display_frame(int frame_num, SSD1306 &display) { ... }
```

## Arduino Integration

### Using with SSD1306 OLED Display

```cpp
#include "animation_animation.h"
#include <Adafruit_SSD1306.h>

Adafruit_SSD1306 display(128, 64, &Wire, -1);

void setup() {
    display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
}

int current_frame = 0;
unsigned long last_frame_time = 0;

void loop() {
    if (millis() - last_frame_time >= pgm_read_word(&frame_durations[current_frame])) {
        display.clearDisplay();
        display_frame(current_frame, display);
        display.display();
        
        last_frame_time = millis();
        current_frame = (current_frame + 1) % FRAME_COUNT;
    }
}
```

## Image Specifications

**Best Results With:**
- Simple, high-contrast images
- Solid colors (monochrome conversion works best)
- Animated GIFs with clear frames
- Relatively small file sizes (large GIFs = large C code)

**Avoid:**
- Photographs with many gray tones
- Complex gradients
- Very high resolution source GIFs

## Output Format

Frames are stored in horizontal byte-packing format:
- 8 pixels per byte
- Each row padded to byte boundary
- Most significant bit is leftmost pixel
- 1 = pixel ON (white), 0 = pixel OFF (black)

## Tips

1. **Dithering**: The default Floyd-Steinberg dithering produces better quality. Use `--no-dither` for simple threshold conversion.
2. **Resolution**: Match your OLED display resolution (typically 128x64 or 128x32)
3. **File Size**: Each frame = `(width / 8) * height` bytes. A 128x64 animation with 30 frames = ~240KB of data
4. **Performance**: Store frame data in PROGMEM to save RAM on microcontrollers

## Common OLED Resolutions

- **SSD1306**: 128x64, 128x32
- **SH1106**: 128x64, 128x32
- **Custom**: Any size

## Troubleshooting

**Script not found**: Make sure you're in the correct directory
```bash
cd path/to/EZGifConverter
python gif_to_oled.py your_file.gif
```

**PIL/Pillow not installed**:
```bash
pip install --upgrade Pillow numpy
```

**GIF has transparency**: Transparent areas are converted to white in monochrome

## License

Free to use for personal and commercial projects
