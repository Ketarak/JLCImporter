"""
JLC Component Importer — KiCad Action Plugin
Wraps JLC2KiCadLib to import LCSC/JLCPCB components (symbol + footprint + 3D)
directly from the KiCad UI.

Installation:
  1. Install JLC2KiCadLib in KiCad's Python (see README)
  2. Copy this folder to:
     - Linux:   ~/.local/share/kicad/9.0/scripting/plugins/jlc_importer/
     - Windows: %APPDATA%/kicad/9.0/scripting/plugins/jlc_importer/
     - macOS:   ~/Library/Preferences/kicad/9.0/scripting/plugins/jlc_importer/
  3. Restart KiCad — the plugin appears in Tools > External Plugins
"""

import os
import logging
from types import SimpleNamespace
from pathlib import Path

import pcbnew
import wx


DEFAULT_LIB_DIR = os.path.join(os.path.expanduser("~"), "KiCad_JLC_Libs")
DEFAULT_SYMBOL_LIB = "JLC_Symbols"
DEFAULT_FOOTPRINT_LIB = "JLC_Footprints"


class JLCImporterDialog(wx.Dialog):

    def __init__(self, parent):
        super().__init__(parent, title="JLC Component Importer", size=(520, 520))
        self.SetMinSize((520, 480))

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        box_comp = wx.StaticBoxSizer(wx.VERTICAL, panel, "Component(s)")
        lbl = wx.StaticText(panel, label="LCSC part number(s), comma-separated:")
        self.txt_components = wx.TextCtrl(panel, value="C12345")
        box_comp.Add(lbl, 0, wx.ALL, 4)
        box_comp.Add(self.txt_components, 0, wx.EXPAND | wx.ALL, 4)
        main_sizer.Add(box_comp, 0, wx.EXPAND | wx.ALL, 8)

        box_dir = wx.StaticBoxSizer(wx.VERTICAL, panel, "Output directory")
        dir_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.txt_output_dir = wx.TextCtrl(panel, value=DEFAULT_LIB_DIR)
        btn_browse = wx.Button(panel, label="Browse…")
        btn_browse.Bind(wx.EVT_BUTTON, self._on_browse)
        dir_sizer.Add(self.txt_output_dir, 1, wx.EXPAND | wx.RIGHT, 4)
        dir_sizer.Add(btn_browse, 0)
        box_dir.Add(dir_sizer, 0, wx.EXPAND | wx.ALL, 4)
        main_sizer.Add(box_dir, 0, wx.EXPAND | wx.ALL, 8)

        box_libs = wx.StaticBoxSizer(wx.VERTICAL, panel, "Library names")
        grid = wx.FlexGridSizer(2, 2, 4, 8)
        grid.AddGrowableCol(1, 1)
        grid.Add(wx.StaticText(panel, label="Symbol lib:"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_sym_lib = wx.TextCtrl(panel, value=DEFAULT_SYMBOL_LIB)
        grid.Add(self.txt_sym_lib, 1, wx.EXPAND)
        grid.Add(wx.StaticText(panel, label="Footprint lib:"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.txt_fp_lib = wx.TextCtrl(panel, value=DEFAULT_FOOTPRINT_LIB)
        grid.Add(self.txt_fp_lib, 1, wx.EXPAND)
        box_libs.Add(grid, 0, wx.EXPAND | wx.ALL, 4)
        main_sizer.Add(box_libs, 0, wx.EXPAND | wx.ALL, 8)

        box_opts = wx.StaticBoxSizer(wx.VERTICAL, panel, "Options")
        self.chk_symbol = wx.CheckBox(panel, label="Create symbol")
        self.chk_footprint = wx.CheckBox(panel, label="Create footprint")
        self.chk_3d = wx.CheckBox(panel, label="Download 3D model (STEP)")
        self.chk_skip = wx.CheckBox(panel, label="Skip existing components")
        self.chk_symbol.SetValue(True)
        self.chk_footprint.SetValue(True)
        self.chk_3d.SetValue(True)
        self.chk_skip.SetValue(False)
        for chk in (self.chk_symbol, self.chk_footprint, self.chk_3d, self.chk_skip):
            box_opts.Add(chk, 0, wx.ALL, 3)
        main_sizer.Add(box_opts, 0, wx.EXPAND | wx.ALL, 8)

        btn_sizer = wx.StdDialogButtonSizer()
        btn_ok = wx.Button(panel, wx.ID_OK, "Import")
        btn_cancel = wx.Button(panel, wx.ID_CANCEL, "Cancel")
        btn_sizer.AddButton(btn_ok)
        btn_sizer.AddButton(btn_cancel)
        btn_sizer.Realize()
        main_sizer.Add(btn_sizer, 0, wx.ALIGN_RIGHT | wx.ALL, 8)

        panel.SetSizer(main_sizer)
        self.Centre()

    def _on_browse(self, event):
        dlg = wx.DirDialog(self, "Choose output directory", self.txt_output_dir.GetValue())
        if dlg.ShowModal() == wx.ID_OK:
            self.txt_output_dir.SetValue(dlg.GetPath())
        dlg.Destroy()

    def get_component_ids(self):
        raw = self.txt_components.GetValue()
        return [c.strip() for c in raw.replace(";", ",").split(",") if c.strip()]

    def build_args(self):
        models = ["STEP"] if self.chk_3d.GetValue() else []
        return SimpleNamespace(
            output_dir=self.txt_output_dir.GetValue(),
            symbol_creation=self.chk_symbol.GetValue(),
            footprint_creation=self.chk_footprint.GetValue(),
            symbol_lib=self.txt_sym_lib.GetValue(),
            symbol_lib_dir="symbol",
            footprint_lib=self.txt_fp_lib.GetValue(),
            models=models,
            model_dir="packages3d",
            model_base_variable="",
            skip_existing=self.chk_skip.GetValue(),
        )
def _add_venv_to_path():
    import sys
    from pathlib import Path
    plugin_dir = Path(__file__).parent
    candidates = [
        Path.home() / ".kicad-venv",
        plugin_dir / ".venv",
    ]
    for venv_path in candidates:
        if venv_path.exists():
            lib_dir = venv_path / "lib"
            if lib_dir.exists():
                for sub in lib_dir.iterdir():
                    if sub.is_dir() and sub.name.startswith("python"):
                        site_packages = sub / "site-packages"
                        if site_packages.exists() and str(site_packages) not in sys.path:
                            sys.path.insert(0, str(site_packages))
            site_packages_win = venv_path / "Lib" / "site-packages"
            if site_packages_win.exists() and str(site_packages_win) not in sys.path:
                sys.path.insert(0, str(site_packages_win))


class JLCImporterPlugin(pcbnew.ActionPlugin):
    def defaults(self):
        self.name = "JLC Component Importer"
        self.category = "Library Management"
        self.description = (
            "Import symbols, footprints and 3D models from LCSC/JLCPCB "
            "using JLC2KiCadLib"
        )

    def Run(self):
        _add_venv_to_path()
        try:
            from JLC2KiCadLib.JLC2KiCadLib import add_component
        except ImportError:
            msg = (
                "JLC2KiCadLib is not installed.\n\n"
                "To install it, open the KiCad Scripting Console (Tools → Scripting Console) and run:\n\n"
                "import subprocess, sys\n"
                "try:\n"
                "    subprocess.run([sys.executable, '-m', 'pip', 'install', 'JLC2KiCadLib'], check=True)\n"
                "except subprocess.CalledProcessError:\n"
                "    subprocess.run([sys.executable, '-m', 'pip', 'install', '--user', '--break-system-packages', 'JLC2KiCadLib'])\n\n"
                "Then restart KiCad."
            )
            wx.MessageBox(
                msg,
                "Missing dependency",
                wx.OK | wx.ICON_ERROR,
            )
            return

        dlg = JLCImporterDialog(None)
        if dlg.ShowModal() != wx.ID_OK:
            dlg.Destroy()
            return

        component_ids = dlg.get_component_ids()
        args = dlg.build_args()
        dlg.Destroy()

        if not component_ids:
            wx.MessageBox("No component IDs provided.", "Warning", wx.OK | wx.ICON_WARNING)
            return

        progress = wx.ProgressDialog(
            "Importing components",
            "Starting…",
            maximum=len(component_ids),
            style=wx.PD_APP_MODAL | wx.PD_AUTO_HIDE | wx.PD_CAN_ABORT,
        )

        logging.basicConfig(level=logging.INFO)
        success, failed = [], []

        for i, comp_id in enumerate(component_ids):
            cont, _ = progress.Update(i, f"Importing {comp_id}…")
            if not cont:
                break
            try:
                add_component(comp_id, args)
                success.append(comp_id)
            except Exception as exc:
                logging.exception(f"Failed to import {comp_id}")
                failed.append((comp_id, str(exc)))

        progress.Destroy()

        registered = self._register_libraries(args)

        msg_parts = [f"Imported: {', '.join(success) if success else 'none'}"]
        if failed:
            msg_parts.append("Failed:")
            for cid, err in failed:
                msg_parts.append(f"  {cid}: {err}")
        if registered:
            msg_parts.append(f"\nLibraries registered in KiCad:\n  {', '.join(registered)}")
        msg_parts.append(f"\nFiles written to: {args.output_dir}")
        msg_parts.append("\nRestart KiCad to use the new libraries.")

        wx.MessageBox("\n".join(msg_parts), "Import complete", wx.OK | wx.ICON_INFORMATION)

    @staticmethod
    def _register_libraries(args):
        registered = []
        output = Path(args.output_dir)

        if args.footprint_creation:
            fp_dir = output / f"{args.footprint_lib}.pretty"
            if not fp_dir.is_dir():
                fp_dir = output / args.footprint_lib
            if fp_dir.is_dir():
                fp_table = _find_global_fp_lib_table()
                if fp_table and _add_fp_lib_entry(fp_table, args.footprint_lib, fp_dir):
                    registered.append(f"{args.footprint_lib} (footprint)")

        if args.symbol_creation:
            sym_file = output / "symbol" / f"{args.symbol_lib}.kicad_sym"
            if not sym_file.exists():
                sym_file = output / f"{args.symbol_lib}.kicad_sym"
            if sym_file.exists():
                sym_table = _find_global_sym_lib_table()
                if sym_table and _add_sym_lib_entry(sym_table, args.symbol_lib, sym_file):
                    registered.append(f"{args.symbol_lib} (symbol)")

        return registered


# ---------------------------------------------------------------------------
#  sym-lib-table helpers
# ---------------------------------------------------------------------------

def _find_global_sym_lib_table() -> "Path | None":
    candidates = [
        Path(os.environ.get("APPDATA", "")) / "kicad" / "9.0" / "sym-lib-table",
        Path(os.environ.get("APPDATA", "")) / "kicad" / "8.0" / "sym-lib-table",
        Path.home() / ".config" / "kicad" / "9.0" / "sym-lib-table",
        Path.home() / ".config" / "kicad" / "8.0" / "sym-lib-table",
        Path.home() / ".config" / "kicad" / "7.0" / "sym-lib-table",
        Path.home() / "Library" / "Preferences" / "kicad" / "9.0" / "sym-lib-table",
        Path.home() / "Library" / "Preferences" / "kicad" / "8.0" / "sym-lib-table",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def _add_sym_lib_entry(table_path: Path, lib_name: str, lib_file: Path) -> bool:
    try:
        content = table_path.read_text(encoding="utf-8")
        if f'(name "{lib_name}")' in content:
            return False
        entry = f'  (lib (name "{lib_name}")(type "KiCad")(uri "{lib_file.as_posix()}")(options "")(descr "Auto-imported from JLCPCB"))\n'
        content = content.rstrip().rstrip(")")
        content += f"\n{entry})\n"
        table_path.write_text(content, encoding="utf-8", newline="\n")
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
#  fp-lib-table helpers
# ---------------------------------------------------------------------------

def _find_global_fp_lib_table() -> "Path | None":
    candidates = [
        Path(os.environ.get("APPDATA", "")) / "kicad" / "9.0" / "fp-lib-table",
        Path(os.environ.get("APPDATA", "")) / "kicad" / "8.0" / "fp-lib-table",
        Path.home() / ".config" / "kicad" / "9.0" / "fp-lib-table",
        Path.home() / ".config" / "kicad" / "8.0" / "fp-lib-table",
        Path.home() / ".config" / "kicad" / "7.0" / "fp-lib-table",
        Path.home() / "Library" / "Preferences" / "kicad" / "9.0" / "fp-lib-table",
        Path.home() / "Library" / "Preferences" / "kicad" / "8.0" / "fp-lib-table",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def _add_fp_lib_entry(table_path: Path, lib_name: str, lib_dir: Path) -> bool:
    try:
        content = table_path.read_text(encoding="utf-8")
        if f'(name "{lib_name}")' in content:
            return False
        entry = f'  (lib (name "{lib_name}")(type "KiCad")(uri "{lib_dir.as_posix()}")(options "")(descr "Auto-imported from JLCPCB"))\n'
        content = content.rstrip().rstrip(")")
        content += f"\n{entry})\n"
        table_path.write_text(content, encoding="utf-8", newline="\n")
        return True
    except Exception:
        return False
