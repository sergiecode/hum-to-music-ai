# 🎵 Hum-to-Music AI

> Convert humming into realistic instrument sounds using AI-powered pitch detection and synthesis

Created by **Sergie Code** - AI Tools for Musicians  
🎬 [YouTube Channel](https://youtube.com/@sergiocode) | 💻 Teaching Programming & AI for Creative Applications

---

## 🎯 Purpose

**Hum-to-Music AI** transforms your humming into professional-quality musical audio using advanced AI pitch detection and synthesis techniques. The system captures the melodic essence of your humming and converts it into realistic instrument sounds that can be easily integrated into music production workflows, DAWs, or other applications.

Perfect for:
- **Musicians** who want to quickly capture melody ideas
- **Composers** looking to prototype musical phrases
- **Developers** building music-related applications
- **Content creators** needing custom musical elements
- **Music educators** demonstrating melodic concepts

---

## 🔧 How It Works

The system uses a sophisticated **3-stage pipeline**:

### Stage 1: Audio Input 🎤
- Accepts WAV files containing humming or vocal melodies
- Processes mono audio at 22kHz for optimal pitch detection
- Handles various recording qualities and background noise levels

### Stage 2: Pitch Detection → MIDI 🎼
- **CREPE (Convolutional Representation for Pitch Estimation)**: State-of-the-art neural network for accurate pitch detection
- Converts detected frequencies to MIDI note numbers with confidence scoring
- Filters out low-confidence detections to ensure clean output
- Groups consecutive notes and handles silence appropriately
- Outputs standard MIDI files compatible with all music software

### Stage 3: MIDI → Synthesized Audio 🎹
- **FluidSynth**: Professional-grade software synthesizer
- Uses SoundFont (.sf2) files for realistic instrument timbres
- Supports 128 MIDI instruments (piano, guitar, violin, trumpet, etc.)
- Outputs high-quality WAV audio at 44.1kHz
- Fallback to pretty_midi synthesis when FluidSynth unavailable

---

## 🚀 Installation

### Prerequisites

1. **Python 3.8+**
   ```bash
   python --version  # Ensure 3.8 or higher
   ```

2. **FluidSynth** (for high-quality audio synthesis)
   
   **Windows:**
   ```bash
   # Using conda (recommended)
   conda install -c conda-forge fluidsynth
   
   # Or download from: https://github.com/FluidSynth/fluidsynth/releases
   ```
   
   **macOS:**
   ```bash
   brew install fluidsynth
   ```
   
   **Linux (Ubuntu/Debian):**
   ```bash
   sudo apt-get install fluidsynth
   ```

3. **SoundFont File** (for realistic instruments)
   ```bash
   # Download a free SoundFont (e.g., FluidR3_GM.sf2)
   # Place in project root or specify path when running
   wget https://archive.org/download/GeneralUser/GeneralUser_GS_1.471.zip
   ```

### Python Dependencies

1. **Clone or download** this repository
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   The requirements include:
   - `numpy`, `librosa`, `soundfile` - Audio processing
   - `tensorflow`, `crepe` - AI pitch detection
   - `pretty_midi` - MIDI manipulation
   - `pyfluidsynth` - Audio synthesis
   - `scipy`, `matplotlib` - Support libraries

---

## 📖 Usage

### Quick Start

1. **Place your humming audio** in the `data/` folder (WAV format recommended)

2. **Run the complete pipeline:**
   ```bash
   cd backend
   python main.py ../data/your_humming.wav
   ```

3. **Find your generated files** in the `outputs/` folder:
   - `your_humming.mid` - MIDI file
   - `your_humming_synthesized.wav` - Audio file

### Advanced Usage

#### Custom Instrument Selection
```bash
# Piano (default)
python main.py input.wav --instrument 0

# Acoustic Guitar
python main.py input.wav --instrument 24

# Violin
python main.py input.wav --instrument 40

# Trumpet
python main.py input.wav --instrument 56

# List all available instruments
python main.py --list-instruments
```

#### Fine-tune Pitch Detection
```bash
# More sensitive (captures subtle pitch changes)
python main.py input.wav --confidence 0.3

# More selective (only confident detections)
python main.py input.wav --confidence 0.7
```

#### Custom Output Location
```bash
python main.py input.wav --output ./my_music_folder
```

#### Use Custom SoundFont
```bash
python main.py input.wav --soundfont path/to/your/soundfont.sf2
```

### Individual Components

#### Just Convert to MIDI:
```bash
python pitch2midi.py
# Edit the file to specify your input/output paths
```

#### Just Synthesize MIDI:
```bash
python synth.py
# Edit the file to specify your MIDI input path
```

---

## 📁 Project Structure

```
hum-to-music-ai/
├── backend/                 # Python implementation
│   ├── main.py             # Complete pipeline orchestrator
│   ├── pitch2midi.py       # Audio → MIDI conversion
│   └── synth.py            # MIDI → Audio synthesis
├── data/                   # Input audio files
│   └── (place your humming WAV files here)
├── outputs/                # Generated MIDI and audio files
│   ├── *.mid              # Generated MIDI files
│   └── *.wav              # Synthesized audio files
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

---

## 🔌 Integration with Other Applications

### For Music Producers & DAWs

**Generated MIDI files** can be directly imported into:
- **Ableton Live**, **Logic Pro**, **Pro Tools**
- **FL Studio**, **Cubase**, **Reaper**
- **GarageBand**, **Studio One**

**Generated audio files** can be:
- Loaded as audio tracks in any DAW
- Used as reference for further arrangement
- Layered with other instruments

### For Developers & APIs

#### Python Integration
```python
from backend.main import HumToMusicPipeline

# Initialize pipeline
pipeline = HumToMusicPipeline()

# Process humming
result = pipeline.process_humming("input.wav", "output/")

if result["success"]:
    midi_file = result["midi_path"]
    audio_file = result["audio_path"]
    # Use files in your application
```

#### REST API Wrapper Example
```python
from flask import Flask, request, send_file
import tempfile
import os

app = Flask(__name__)
pipeline = HumToMusicPipeline()

@app.route('/convert', methods=['POST'])
def convert_humming():
    audio_file = request.files['audio']
    
    with tempfile.NamedTemporaryFile(suffix='.wav') as temp_input:
        audio_file.save(temp_input.name)
        
        result = pipeline.process_humming(temp_input.name)
        
        if result["success"]:
            return send_file(result["audio_path"])
        else:
            return {"error": result["error"]}, 400
```

### For Mobile & Web Applications

- **Web**: Use with Web Audio API for browser-based music creation
- **Mobile**: Integrate with iOS Core Audio or Android MediaPlayer
- **Cross-platform**: Build with frameworks like React Native or Flutter

---

## 🎛️ Customization & Extensibility

### Adding New Instruments
1. **Use different MIDI program numbers** (0-127)
2. **Load custom SoundFonts** with specialized instruments
3. **Modify synthesis parameters** in `synth.py`

### Improving Pitch Detection
- **Adjust CREPE model capacity**: `'tiny'`, `'small'`, `'medium'`, `'large'`, `'full'`
- **Modify confidence thresholds** based on input quality
- **Implement post-processing** filters for smoother note transitions

### Audio Processing Enhancements
- **Add effects**: Reverb, chorus, EQ in the synthesis stage
- **Multi-track support**: Detect and separate multiple vocal lines
- **Real-time processing**: Adapt for live humming input

### Integration Examples

#### Discord Bot
```python
@bot.command()
async def hum_to_music(ctx):
    # Get voice message, convert, send back synthesized audio
    pass
```

#### MIDI Controller Integration
```python
# Send generated MIDI to hardware synthesizers
import mido
port = mido.open_output('Your MIDI Device')
# Send MIDI messages from generated file
```

#### Streaming Service
```python
# Process uploaded humming files
# Store results in cloud storage
# Provide download links or streaming URLs
```

---

## 🛠️ Troubleshooting

### Common Issues

#### FluidSynth Installation Problems
```bash
# Try conda instead of pip
conda install -c conda-forge fluidsynth

# Or use system package manager
# Windows: Download from GitHub releases
# macOS: brew install fluidsynth
# Linux: sudo apt-get install fluidsynth
```

#### SoundFont Not Found
```bash
# Download a free SoundFont
wget https://archive.org/download/GeneralUser/GeneralUser_GS_1.471.zip
unzip GeneralUser_GS_1.471.zip

# Or specify path explicitly
python main.py input.wav --soundfont path/to/soundfont.sf2
```

#### Poor Pitch Detection
- **Clean audio**: Record in quiet environment
- **Adjust confidence**: Lower threshold for more notes, higher for cleaner output
- **Humming technique**: Clear, steady humming works best

#### CREPE/TensorFlow Issues
```bash
# Ensure compatible TensorFlow version
pip install tensorflow>=2.8.0,<2.15.0

# On Apple Silicon Macs
pip install tensorflow-macos tensorflow-metal
```

### Performance Optimization

- **Use smaller CREPE models** for faster processing
- **Process shorter audio segments** for memory efficiency
- **Use lower sample rates** for real-time applications

---

## 🤝 Contributing

We welcome contributions! Areas for improvement:

- **Real-time processing** capabilities
- **Multiple voice separation** algorithms
- **Additional synthesis engines** integration
- **Mobile app implementations**
- **Web-based interface** development

---

## 👨‍💻 About the Creator

**Sergie Code** is a software engineer and educator who creates AI tools for musicians and creative professionals. 

- 📸 Instagram: https://www.instagram.com/sergiecode

- 🧑🏼‍💻 LinkedIn: https://www.linkedin.com/in/sergiecode/

- 📽️Youtube: https://www.youtube.com/@SergieCode

- 😺 Github: https://github.com/sergiecode

- 👤 Facebook: https://www.facebook.com/sergiecodeok

- 🎞️ Tiktok: https://www.tiktok.com/@sergiecode

- 🕊️Twitter: https://twitter.com/sergiecode

- 🧵Threads: https://www.threads.net/@sergiecode

### More AI Tools for Musicians Coming Soon:
- Beat generation from audio samples
- Chord progression analysis and suggestion
- Automated music transcription
- Style transfer for musical audio

---

## 🎵 Examples & Demos

Check the `data/` folder for example humming files and see the results in `outputs/` after running the pipeline.

**Input**: Your humming → **Output**: Professional instrument audio + MIDI

Ready to turn your musical ideas into reality? Start humming! 🎤✨
