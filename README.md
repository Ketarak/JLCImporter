# JLC Component Importer — KiCad 9.0 Plugin

A KiCad 9.0 plugin that wraps [JLC2KiCad_lib](https://github.com/TousstNicolas/JLC2KiCad_lib) to directly import LCSC/JLCPCB components (symbols, footprints, and 3D models) from within the KiCad PCB editor interface.

## Installation

### Method A: Git Clone + Local Virtual Environment (Recommended)

This method keeps the plugin and its dependencies self-contained. It is highly recommended to avoid Python dependency conflicts (especially on modern Linux distributions with PEP 668 or when running KiCad via AppImage/Flatpak).

#### 1. Clone the repository into your KiCad plugins folder

Open a terminal and run the commands matching your operating system:

**Linux**:
```bash
cd ~/.local/share/kicad/9.0/scripting/plugins/
git clone https://github.com/Ketarak/JLCImporter.git jlc_importer
```

**Windows (PowerShell)**:
```powershell
cd "$env:APPDATA\kicad\9.0\scripting\plugins\"
git clone https://github.com/Ketarak/JLCImporter.git jlc_importer
```

**macOS**:
```bash
cd ~/Library/Preferences/kicad/9.0/scripting/plugins/
git clone https://github.com/Ketarak/JLCImporter.git jlc_importer
```
> *Note: For other KiCad versions, replace `9.0` with your target version (e.g., `8.0` or `7.0`).*

#### 2. Create the virtual environment and install the library

Navigate into the cloned directory, create a local `.venv` folder, and install `JLC2KiCadLib` inside it:

**Linux / macOS**:
```bash
cd jlc_importer
python3 -m venv .venv
./.venv/bin/pip install JLC2KiCadLib
```

**Windows**:
```cmd
cd jlc_importer
python -m venv .venv
.venv\Scripts\pip install JLC2KiCadLib
```

The plugin will automatically detect and load the dependency from this local `.venv` subdirectory!

---

### Method B: Global Installation via KiCad Scripting Console (Alternative)

If you prefer to install the library globally in KiCad's Python environment:

1. Open KiCad.
2. In the main window or the PCB Editor, open the Scripting Console via **Tools → Scripting Console**.
3. Copy, paste, and run the following Python code in one line:
   ```python
   import subprocess, sys; try: subprocess.run([sys.executable, "-m", "pip", "install", "JLC2KiCadLib"], check=True) except subprocess.CalledProcessError: subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--break-system-packages", "JLC2KiCadLib"])
   ```

---

### 3. Restart KiCad

Open or restart KiCad. The plugin will be available under **Tools → External Plugins → JLC Component Importer**.

---

## How to Use

1. Click on the plugin in the **Tools → External Plugins** menu.
2. Enter one or more LCSC part numbers (comma-separated, e.g., `C12345, C24112`).
3. Choose the output directory for your libraries and customize library names.
4. Select which assets to generate (Symbol, Footprint, 3D model STEP).
5. Click **Import**.

### Under the Hood
- The plugin downloads component data via EasyEDA APIs.
- It generates `.kicad_sym` symbol libraries and `.kicad_mod` footprint files.
- It downloads and links the STEP 3D models.
- **Automatically registers the libraries** in your global library tables (`sym-lib-table` and `fp-lib-table`), making them ready to use.

---

## Structure

```text
jlc_importer/
├── __init__.py    # Plugin entry point (handles auto-registration)
├── plugin.py      # Main ActionPlugin & wxPython dialog UI
└── README.md      # Documentation
```

## Dependencies

- **KiCad 7.0+** (specifically optimized for **KiCad 9.0**)
- **Python 3.8+**
- **JLC2KiCadLib** (Python package)

