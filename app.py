import re
import os
import json
import traceback
import subprocess
from datetime import datetime

import pikepdf

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton,
    QLineEdit, QCheckBox, QProgressBar, QTextEdit, QScrollArea,
    QHBoxLayout, QVBoxLayout, QGridLayout, QSizePolicy, QFileDialog,
    QStackedWidget, QTableWidget, QTableWidgetItem, QHeaderView,
    QSpacerItem,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QColor

# ── Paths ─────────────────────────────────────────────────────────────────────
APP_DIR      = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE  = os.path.join(APP_DIR, "config.json")
HISTORY_FILE = os.path.join(APP_DIR, "history.json")

# ── Palette ───────────────────────────────────────────────────────────────────
C_BG      = "#0f0f0f"
C_PANEL   = "#171717"
C_CARD    = "#1c1c1c"
C_BORDER  = "#2a2a2a"
C_BORDER2 = "#333333"
C_ACCENT  = "#FFB800"
C_ACCDIM  = "#cc9200"
C_GREEN   = "#00c853"
C_RED     = "#ff4444"
C_BLUE    = "#4fc3f7"
C_PURPLE  = "#ce93d8"
C_TEXT    = "#e8e8e8"
C_SUB     = "#999999"
C_MUTED   = "#555555"

QSS = f"""
* {{
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
    color: {C_TEXT};
    outline: none;
    border: none;
}}
QMainWindow, QWidget {{ background-color: {C_BG}; }}
QLabel, QCheckBox {{ background-color: transparent; }}
QScrollArea {{ background-color: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background-color: transparent; }}

/* ── Tooltips — rich dark panel ── */
QToolTip {{
    background-color: #161616;
    color: {C_TEXT};
    border: 1px solid #3a3000;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 12px;
    line-height: 1.5;
}}

/* ── Header title ── */
QLabel#app_title {{
    font-size: 28px;
    font-weight: 900;
    color: {C_ACCENT};
    letter-spacing: 4px;
}}
QLabel#app_sub {{
    font-size: 11px;
    color: #666666;
    letter-spacing: 0.8px;
}}

/* ── Version badge ── */
QLabel#app_version {{
    font-size: 9px;
    color: #444444;
    letter-spacing: 1px;
    background-color: transparent;
}}

/* ── Top tab bar ── */
QWidget#tabbar {{
    background-color: {C_BG};
    border-bottom: 1px solid {C_BORDER};
}}
QPushButton.tab {{
    background-color: transparent;
    color: {C_SUB};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    padding: 7px 22px;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 0.8px;
}}
QPushButton.tab:hover {{
    color: {C_TEXT};
    border-color: #444;
    background-color: #1a1a1a;
}}
QPushButton.tab[active="true"] {{
    background-color: {C_ACCENT};
    color: {C_BG};
    border-color: {C_ACCENT};
    font-weight: bold;
}}

/* ── Section tag labels ── */
QLabel.tag {{
    color: {C_ACCENT};
    border: 1px solid {C_ACCENT};
    border-radius: 4px;
    padding: 3px 10px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.5px;
    background-color: rgba(255, 184, 0, 6);
}}
QLabel.tag_green {{
    color: {C_GREEN};
    border: 1px solid {C_GREEN};
    border-radius: 4px;
    padding: 3px 10px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.5px;
    background-color: rgba(0, 200, 83, 6);
}}

/* ── Cards / panels ── */
QFrame.panel {{
    background-color: {C_PANEL};
    border: 1px solid {C_BORDER};
    border-radius: 8px;
}}
QFrame.panel_accent {{
    background-color: {C_PANEL};
    border: 1px solid #3a3000;
    border-radius: 8px;
}}

/* ── Inputs ── */
QLineEdit {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER2};
    border-radius: 6px;
    padding: 10px 14px;
    color: {C_TEXT};
    font-size: 13px;
    selection-background-color: {C_ACCENT};
    selection-color: {C_BG};
}}
QLineEdit:focus {{
    border-color: {C_ACCENT};
    background-color: #1e1e1e;
}}
QLineEdit::placeholder {{ color: {C_MUTED}; }}
QLineEdit:disabled {{
    background-color: #141414;
    color: {C_MUTED};
    border-color: {C_BORDER};
}}

/* ── Generic buttons ── */
QPushButton {{
    background-color: transparent;
    color: {C_TEXT};
    border: 1px solid {C_BORDER2};
    border-radius: 6px;
    padding: 10px 20px;
    font-size: 13px;
    font-family: 'Segoe UI', 'Arial', sans-serif;
    min-height: 20px;
    min-width: 80px;
}}
QPushButton:hover {{
    background-color: #252525;
    border-color: {C_SUB};
}}
QPushButton:pressed {{ background-color: #2e2e2e; }}
QPushButton:disabled {{
    background-color: #141414;
    color: {C_MUTED};
    border-color: {C_BORDER};
}}

/* ── Yellow accent button ── */
QPushButton#btn_accent {{
    background-color: {C_ACCENT};
    color: {C_BG};
    font-weight: bold;
    font-size: 13px;
    border: none;
    border-radius: 6px;
    padding: 10px 22px;
}}
QPushButton#btn_accent:hover {{ background-color: #ffcc33; }}
QPushButton#btn_accent:pressed {{ background-color: {C_ACCDIM}; }}
QPushButton#btn_accent:disabled {{
    background-color: #3a3000;
    color: {C_MUTED};
}}

/* ── Green primary button ── */
QPushButton#btn_primary {{
    background-color: {C_GREEN};
    color: {C_BG};
    font-weight: bold;
    font-size: 14px;
    border: none;
    border-radius: 8px;
    padding: 14px 28px;
    letter-spacing: 1.5px;
}}
QPushButton#btn_primary:hover {{ background-color: #33d66c; }}
QPushButton#btn_primary:pressed {{ background-color: #00a844; }}
QPushButton#btn_primary:disabled {{
    background-color: #0a2e18;
    color: {C_MUTED};
}}

/* ── Red danger button ── */
QPushButton#btn_danger {{
    background-color: {C_RED};
    color: {C_BG};
    font-weight: bold;
    border: none;
    border-radius: 6px;
    padding: 9px 18px;
}}
QPushButton#btn_danger:hover {{ background-color: #ff6666; }}
QPushButton#btn_danger:pressed {{ background-color: #cc3333; }}

/* ── Cancel button ── */
QPushButton#btn_cancel {{
    background-color: transparent;
    color: {C_RED};
    border: 1px solid {C_RED};
    font-weight: bold;
    border-radius: 6px;
    padding: 9px 18px;
}}
QPushButton#btn_cancel:hover {{
    background-color: {C_RED};
    color: {C_BG};
}}

/* ── Eye / toggle button ── */
QPushButton#btn_eye {{
    background-color: {C_CARD};
    color: {C_SUB};
    border: 1px solid {C_BORDER2};
    border-radius: 6px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 0.5px;
    padding: 9px 10px;
    min-width: 64px;
    max-width: 64px;
}}
QPushButton#btn_eye:hover {{
    color: {C_ACCENT};
    border-color: {C_ACCENT};
    background-color: transparent;
}}

/* ── FAQ help button ── */
QPushButton#btn_faq {{
    background-color: transparent;
    color: #666;
    border: 1px solid #333;
    border-radius: 11px;
    font-size: 11px;
    font-weight: bold;
    padding: 0px;
    min-width: 22px; max-width: 22px;
    min-height: 22px; max-height: 22px;
}}
QPushButton#btn_faq:hover {{
    color: {C_ACCENT};
    border-color: {C_ACCENT};
    background-color: transparent;
}}

/* ── Scan button ── */
QPushButton#btn_scan {{
    background-color: transparent;
    color: {C_ACCENT};
    border: 1px solid {C_ACCENT};
    font-weight: bold;
    border-radius: 6px;
    padding: 8px 18px;
    font-size: 12px;
    letter-spacing: 0.5px;
}}
QPushButton#btn_scan:hover {{
    background-color: {C_ACCENT};
    color: {C_BG};
}}
QPushButton#btn_scan:disabled {{
    color: {C_MUTED};
    border-color: {C_BORDER};
}}

/* ── Checkbox ── */
QCheckBox {{
    color: {C_SUB};
    spacing: 8px;
    font-size: 13px;
}}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border-radius: 4px;
    border: 1px solid {C_BORDER2};
    background-color: {C_CARD};
}}
QCheckBox::indicator:checked {{
    background-color: {C_ACCENT};
    border-color: {C_ACCENT};
}}
QCheckBox:hover {{
    color: {C_TEXT};
    background-color: transparent;
}}

/* ── Progress bar ── */
QProgressBar {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-radius: 5px;
    height: 12px;
    font-size: 0px;
}}
QProgressBar::chunk {{
    background-color: {C_ACCENT};
    border-radius: 5px;
}}
QProgressBar#prog_green::chunk {{ background-color: {C_GREEN}; }}

/* ── Text / log areas ── */
QTextEdit {{
    background-color: #141414;
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    color: {C_TEXT};
    font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 11px;
    padding: 10px;
    selection-background-color: {C_ACCENT};
    selection-color: {C_BG};
}}

/* ── Table ── */
QTableWidget {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    gridline-color: {C_BORDER};
    color: {C_TEXT};
    font-size: 12px;
}}
QTableWidget::item {{
    padding: 6px 10px;
    border: none;
}}
QTableWidget::item:selected {{
    background-color: #2a2200;
    color: {C_ACCENT};
}}
QTableWidget::item:alternate {{
    background-color: #1a1a1a;
}}
QHeaderView::section {{
    background-color: #141414;
    color: {C_ACCENT};
    border: none;
    border-bottom: 1px solid {C_BORDER};
    border-right: 1px solid {C_BORDER};
    padding: 8px 10px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.2px;
}}

/* ── Scroll bars ── */
QScrollBar:vertical {{
    background-color: {C_BG};
    width: 6px; border-radius: 3px; margin: 0;
}}
QScrollBar::handle:vertical {{
    background-color: #2a2a2a;
    border-radius: 3px; min-height: 28px;
}}
QScrollBar::handle:vertical:hover {{ background-color: #404040; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background-color: {C_BG};
    height: 6px; border-radius: 3px; margin: 0;
}}
QScrollBar::handle:horizontal {{
    background-color: #2a2a2a;
    border-radius: 3px; min-width: 28px;
}}
QScrollBar::handle:horizontal:hover {{ background-color: #404040; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ── Separators ── */
QFrame[frameShape="4"], QFrame[frameShape="5"] {{
    color: {C_BORDER};
    max-height: 1px;
}}
"""

# ── Config / History ──────────────────────────────────────────────────────────
_DEFAULT_CFG = {"output_suffix": "_limpo", "notify_on_finish": True, "verify_output": True}

def load_config():
    cfg = dict(_DEFAULT_CFG)
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg

def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass

def load_history():
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def _save_history(entries):
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(entries[-500:], f, indent=2, ensure_ascii=False)
    except Exception:
        pass

def add_history(entry):
    h = load_history()
    h.append(entry)
    _save_history(h)

# ── Windows notification ──────────────────────────────────────────────────────
def win_notify(title: str, message: str):
    try:
        t = title.replace("'", ""); m = message.replace("'", "")
        ps = (
            "Add-Type -AssemblyName System.Windows.Forms;"
            "$n=New-Object System.Windows.Forms.NotifyIcon;"
            "$n.Icon=[System.Drawing.SystemIcons]::Information;"
            "$n.Visible=$true;"
            f"$n.ShowBalloonTip(5000,'{t}','{m}',"
            "[System.Windows.Forms.ToolTipIcon]::Info);"
            "Start-Sleep 6;$n.Dispose()"
        )
        subprocess.Popen(
            ["powershell", "-WindowStyle", "Hidden", "-NonInteractive", "-Command", ps],
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except Exception:
        pass

# ── Regex / PDF logic ─────────────────────────────────────────────────────────
EMAIL_RE = re.compile(r'[^\s()\[\]<>]+@[^\s()\[\]<>]+')
# CPF: exige separadores explícitos (000.000.000-00) OU 11 dígitos seguidos.
# NÃO aceita espaço como separador para evitar falsos positivos com coordenadas PDF.
CPF_RE   = re.compile(r'\b(?:\d{3}[\.\-]\d{3}[\.\-]\d{3}[\.\-]\d{2}|\d{11})\b')
WATERMARK_RE = re.compile(
    r'^Q\s*(?:/\w+\s+[\d.]+\s+Tf\s*)?(?:/\w+\s+gs\s*)?'
    r'(?:/\w+\s+cs\s*)?(?:[\d.\s]+sc\s*)?(?:\s*BT\b.*?\bET\s*)*\s*$',
    re.DOTALL,
)

def _clean_stream(raw: bytes):
    logs, removed = [], 0
    try:
        text = raw.decode("latin-1")
    except Exception as e:
        return raw, [f"  [AVISO] {e}"], 0
    original = text
    stripped = text.strip()
    if stripped and WATERMARK_RE.match(stripped):
        blocks = re.findall(r'BT\b.*?\bET', text, flags=re.DOTALL)
        for b in blocks:
            logs.append(f"  [WATERMARK] {b[:80].strip()!r}"); removed += 1
        if blocks:
            logs.append(f"  [ESVAZIADO] Stream watermark puro — {len(raw)} bytes")
            return b"", logs, removed
        return raw, logs, 0
    def _rm(pattern, label):
        nonlocal text, removed
        full = r'BT\b.*?' + pattern + r'.*?\bET'
        for b in re.findall(full, text, flags=re.DOTALL):
            logs.append(f"  [REMOVIDO {label}] {b[:80].strip()!r}"); removed += 1
        if removed:
            text = re.sub(full, '', text, flags=re.DOTALL)
    _rm(r'[^\s()\[\]<>]+@[^\s()\[\]<>]+', 'E-MAIL')
    # CPF NÃO é pesquisado em streams de conteúdo: streams usam IDs binários de glifos
    # (ex: <0183>, <028D>) cujos dígitos hexadecimais causam falsos positivos inevitáveis.
    # CPF só é verificado em metadados XMP e /Info, onde os valores são texto puro.
    if text != original:
        return text.encode("latin-1"), logs, removed
    return raw, logs, 0

def process_pdf(input_path, output_path, password="", log_fn=None, dry_run=False, verify=True):
    import tempfile, gc, time as _time
    def log(m):
        if log_fn: log_fn(m)
    stats = {"changes": 0, "valid": False, "dry_run": dry_run}
    kw = {"password": password} if password else {}
    log(f"{'[DRY-RUN] ' if dry_run else ''}Abrindo: {input_path}")

    # Variáveis para ação pós-fechamento do PDF
    _pending_replace = None   # (tmp_path, output_path) se precisar substituir
    _pending_out     = None   # output_path se salvou direto

    with pikepdf.open(input_path, **kw) as pdf:
        log(f"PDF aberto — {len(pdf.pages)} página(s)")
        for page_num, page in enumerate(pdf.pages, start=1):
            log(f"Página {page_num}...")
            contents = page.get("/Contents")
            if not contents: log("  Sem /Contents, pulando."); continue
            items = list(contents) if isinstance(contents, pikepdf.Array) else [contents]
            n = len(items)
            order = ([n - 1] + list(range(n - 1))) if n > 1 else [0]
            if n > 1: log(f"  {n} streams — verificando último primeiro (padrão Hotmart)")
            for idx in order:
                item = items[idx]; is_last = (idx == n - 1)
                try: raw = item.read_bytes()
                except Exception as e: log(f"  [ERRO] Stream {idx}: {e}"); continue
                cleaned, slogs, n_rem = _clean_stream(raw)
                for m in slogs: log(m)
                if cleaned != raw:
                    label = f"último(#{idx})" if is_last else f"#{idx}"
                    if not dry_run:
                        try:
                            item.write(cleaned)
                            log(f"  Stream {label}: {n_rem} item(s) removido(s) ({len(raw)}→{len(cleaned)} bytes)")
                            if is_last: log("  ✔ Padrão Hotmart confirmado")
                        except Exception as e: log(f"  [ERRO] Stream {idx}: {e}")
                    else: log(f"  [DRY-RUN] Stream {label}: {n_rem} item(s) encontrado(s)")
                    stats["changes"] += n_rem
                else:
                    if is_last and n > 1: log("  Último stream limpo — verificando demais...")
        log("Verificando metadados XMP...")
        try:
            with pdf.open_metadata() as meta:
                to_del = [k for k, v in meta.items() if EMAIL_RE.search(str(v)) or CPF_RE.search(str(v))]
                for k in to_del:
                    log(f"  [{'DRY-RUN ' if dry_run else ''}REMOVIDO] XMP {k}")
                    if not dry_run: del meta[k]
                    stats["changes"] += 1
                if not to_del: log("  XMP limpo.")
        except Exception as e: log(f"  [AVISO] XMP: {e}")
        log("Verificando /Info...")
        if "/Info" in pdf.trailer:
            try:
                info = pdf.trailer["/Info"]
                for key in list(info.keys()):
                    val = str(info.get(key, ""))
                    if EMAIL_RE.search(val) or CPF_RE.search(val) or key == "/Author":
                        log(f"  [{'DRY-RUN ' if dry_run else ''}REMOVIDO] {key} = {val}")
                        if not dry_run: del info[key]
                        stats["changes"] += 1
            except Exception as e: log(f"  [AVISO] /Info: {e}")
        if not dry_run:
            out_dir = os.path.dirname(os.path.abspath(output_path)) or "."
            os.makedirs(out_dir, exist_ok=True)
            overwrite = os.path.abspath(input_path) == os.path.abspath(output_path)
            if overwrite:
                # Salva em temporário; a substituição será feita APÓS fechar o PDF
                tmp_fd, tmp_path = tempfile.mkstemp(suffix='.pdf', dir=out_dir)
                os.close(tmp_fd)
                log(f"Salvando (sobrescrevendo original)…")
                pdf.save(tmp_path)
                _pending_replace = (tmp_path, output_path)
            else:
                log(f"Salvando em: {output_path}")
                pdf.save(output_path)
                _pending_out = output_path
        else:
            log(f"[DRY-RUN] {stats['changes']} item(s) seriam removidos.")
            stats["valid"] = True
    # ── PDF FECHADO — agora podemos substituir o arquivo original com segurança ──
    gc.collect()  # Libera qualquer handle residual do pikepdf

    if _pending_replace:
        tmp_path, dest_path = _pending_replace
        max_retries = 5
        for attempt in range(1, max_retries + 1):
            try:
                os.replace(tmp_path, dest_path)
                break
            except PermissionError:
                if attempt < max_retries:
                    log(f"  [RETRY {attempt}/{max_retries}] Arquivo bloqueado, aguardando 1s…")
                    _time.sleep(1)
                else:
                    log(f"  [ERRO] Não foi possível substituir após {max_retries} tentativas.")
                    try: os.unlink(tmp_path)
                    except: pass
                    raise

    if not dry_run and (_pending_replace or _pending_out):
        log(f"Concluído — {stats['changes']} item(s) removido(s)")
        if verify:
            final_path = _pending_replace[1] if _pending_replace else _pending_out
            log("Verificando integridade...")
            try:
                with pikepdf.open(final_path) as chk:
                    log(f"✔ PDF válido — {len(chk.pages)} página(s)")
                stats["valid"] = True
            except Exception as e: log(f"[AVISO] Verificação: {e}")
    return stats

# ── Workers ───────────────────────────────────────────────────────────────────
class SingleWorker(QThread):
    log_sig = pyqtSignal(str); finished_sig = pyqtSignal(dict); error_sig = pyqtSignal(str)
    def __init__(self, inp, out, pw, dry, verify):
        super().__init__()
        self.inp=inp; self.out=out; self.pw=pw; self.dry=dry; self.verify=verify
    def run(self):
        try:
            self.finished_sig.emit(process_pdf(self.inp, self.out, self.pw,
                log_fn=self.log_sig.emit, dry_run=self.dry, verify=self.verify))
        except pikepdf.PasswordError: self.error_sig.emit("Senha incorreta ou PDF protegido.")
        except Exception:
            self.log_sig.emit(f"[ERRO]\n{traceback.format_exc()}")
            self.error_sig.emit("Erro ao processar — veja os Logs.")

class QueueWorker(QThread):
    log_sig=pyqtSignal(str); item_sig=pyqtSignal(int,str,str)
    prog_sig=pyqtSignal(float); status_sig=pyqtSignal(str,str); done_sig=pyqtSignal(int,int,int)
    def __init__(self, items, pw, dry, verify, cancel_flag, cfg):
        super().__init__()
        self.items=items; self.pw=pw; self.dry=dry
        self.verify=verify; self.cancel=cancel_flag; self.cfg=cfg
    def run(self):
        total=len(self.items); done=errors=0
        for idx, item in enumerate(self.items):
            if self.cancel.is_set():
                for i in range(idx, total): self.item_sig.emit(i, "—  Cancelado", C_MUTED)
                break
            self.item_sig.emit(idx, "⚙  Processando…", C_ACCENT)
            self.log_sig.emit(f"\n[{idx+1}/{total}] {item['rel']}")
            try:
                stats = process_pdf(item["input"], item["output"], self.pw,
                    log_fn=self.log_sig.emit, dry_run=self.dry, verify=self.verify)
                add_history({"timestamp": datetime.now().isoformat(),
                    "input": item["input"], "output": item["output"],
                    "dry_run": self.dry, "changes": stats["changes"], "valid": stats["valid"]})
                st = ("🔍 Escaneado", C_PURPLE) if self.dry else ("✔  Concluído", C_GREEN)
                self.item_sig.emit(idx, st[0], st[1]); done += 1
            except pikepdf.PasswordError:
                self.item_sig.emit(idx, "✘  Senha incorreta", C_RED)
                self.log_sig.emit(f"  [ERRO] Senha: {item['rel']}"); errors += 1
            except Exception:
                self.item_sig.emit(idx, "✘  Erro", C_RED)
                self.log_sig.emit(f"  [ERRO]\n{traceback.format_exc()}"); errors += 1
            processed = done + errors
            self.prog_sig.emit(processed / total)
            color = C_RED if errors else (C_PURPLE if self.dry else C_GREEN)
            self.status_sig.emit(f"{processed}/{total}  •  {done} OK  •  {errors} erro(s)", color)
        self.done_sig.emit(done, errors, total)

# ── UI helpers ────────────────────────────────────────────────────────────────
def tag(text, green=False):
    lbl = QLabel(text.upper())
    lbl.setProperty("class", "tag_green" if green else "tag")
    lbl.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
    return lbl

def tag_row(text, tooltip="", green=False):
    """Tag label + optional FAQ '?' button in a horizontal row."""
    from PyQt6.QtWidgets import QWidget
    w = QWidget(); w.setStyleSheet("background: transparent;")
    h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(6)
    h.addWidget(tag(text, green))
    if tooltip:
        h.addWidget(faq_btn(tooltip))
    h.addStretch()
    return w

def faq_btn(tooltip_text):
    # Formata tooltip: troca \n por quebras HTML e usa estilo rico
    html_tip = tooltip_text.replace('\n', '<br>')
    html = (
        f'<div style="font-size:12px; line-height:1.6; color:#ccc; '
        f'max-width:320px; padding:2px;">'
        f'{html_tip}</div>'
    )
    btn = QPushButton("?")
    btn.setObjectName("btn_faq")
    btn.setToolTip(html)
    btn.setCursor(Qt.CursorShape.WhatsThisCursor)
    btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    return btn

def panel(accent=False):
    f = QFrame(); f.setProperty("class", "panel_accent" if accent else "panel"); return f

def hline():
    f = QFrame(); f.setFrameShape(QFrame.Shape.HLine); return f

def field_label(text):
    lbl = QLabel(text); lbl.setStyleSheet(f"color: {C_SUB}; font-size: 11px;"); return lbl

def status_label():
    lbl = QLabel(""); lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lbl.setWordWrap(True); lbl.setStyleSheet("font-size: 12px;"); return lbl

def clean_filename(path: str) -> str:
    """Limpa o nome do arquivo: troca + por espaço, decodifica %XX, normaliza espaços."""
    from urllib.parse import unquote
    d = os.path.dirname(path)
    name, ext = os.path.splitext(os.path.basename(path))
    name = name.replace('+', ' ')
    name = unquote(name)
    name = re.sub(r'\s+', ' ', name).strip()
    name = re.sub(r'\s*-\s*', ' - ', name)
    cleaned = name + ext
    return os.path.join(d, cleaned) if d else cleaned


class DropLineEdit(QLineEdit):
    def __init__(self, ph="", folder=False):
        super().__init__(); self.setPlaceholderText(ph)
        self.folder = folder; self.setAcceptDrops(True)
    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls(): e.acceptProposedAction()
    def dropEvent(self, e):
        urls = e.mimeData().urls()
        if not urls: return
        path = urls[0].toLocalFile()
        if self.folder and os.path.isdir(path): self.setText(path)
        elif not self.folder and path.lower().endswith(".pdf") and os.path.isfile(path): self.setText(path)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGES
# ═══════════════════════════════════════════════════════════════════════════════

class PageSingle(QWidget):
    switch_logs = pyqtSignal()

    def __init__(self, cfg):
        super().__init__(); self.cfg=cfg; self._worker=None; self._pw_vis=False; self._build()

    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(28,20,28,20); root.setSpacing(12)

        # ── Entrada ──────────────────────────────────────────────────────────
        p1 = panel(); lay1 = QVBoxLayout(p1); lay1.setContentsMargins(14,12,14,14); lay1.setSpacing(8)
        lay1.addWidget(tag_row("Arquivo PDF de entrada",
            "Selecione o PDF que contém dados pessoais injetados como watermark.\n"
            "Suporta arrastar e soltar direto no campo."))
        r1 = QHBoxLayout(); r1.setSpacing(8)
        self.e_in = DropLineEdit("Selecione ou arraste o PDF aqui…")
        r1.addWidget(self.e_in)
        b_in = QPushButton("Escolher Arquivo"); b_in.setObjectName("btn_accent")
        b_in.setFixedWidth(150); b_in.clicked.connect(self._browse_in)
        r1.addWidget(b_in)
        lay1.addLayout(r1)
        # Rename row
        rn = QHBoxLayout(); rn.setSpacing(8)
        self.chk_rename = QCheckBox("  Renomear arquivo (remover +, %XX e outros caracteres especiais)")
        self.chk_rename.stateChanged.connect(self._on_rename_toggle)
        rn.addWidget(self.chk_rename)
        rn.addWidget(faq_btn(
            "Quando ativo, renomeia o arquivo removendo caracteres especiais do nome:\n"
            "  +  →  espaço\n  %20  →  espaço\n  %2B  →  +\n  etc.\n\n"
            "O arquivo original é substituído pelo arquivo limpo com o novo nome.\n"
            "Exemplo: CURSO+DE+PYTHON.pdf  →  CURSO DE PYTHON.pdf"))
        rn.addStretch()
        self.lbl_rename_preview = QLabel("")
        self.lbl_rename_preview.setStyleSheet(f"color:{C_MUTED}; font-size:11px; background:transparent;")
        rn.addWidget(self.lbl_rename_preview)
        lay1.addLayout(rn)
        root.addWidget(p1)

        # ── Senha + Saída ─────────────────────────────────────────────────────
        row_mid = QHBoxLayout(); row_mid.setSpacing(12)

        p2 = panel(); lay2 = QVBoxLayout(p2); lay2.setContentsMargins(14,12,14,14); lay2.setSpacing(8)
        lay2.addWidget(tag_row("Senha do PDF (opcional)",
            "Se o PDF foi protegido com senha, insira aqui.\n"
            "O arquivo de saída será salvo sem senha."))
        r2 = QHBoxLayout(); r2.setSpacing(6)
        self.e_pw = QLineEdit(); self.e_pw.setPlaceholderText("Deixe vazio se não houver senha")
        self.e_pw.setEchoMode(QLineEdit.EchoMode.Password)
        r2.addWidget(self.e_pw)
        self.btn_eye = QPushButton("EXIBIR"); self.btn_eye.setObjectName("btn_eye")
        self.btn_eye.clicked.connect(self._toggle_pw)
        r2.addWidget(self.btn_eye)
        lay2.addLayout(r2)
        row_mid.addWidget(p2)

        p3 = panel(); lay3 = QVBoxLayout(p3); lay3.setContentsMargins(14,12,14,14); lay3.setSpacing(8)
        lay3.addWidget(tag_row("Salvar PDF limpo em",
            "Caminho onde o PDF sem dados pessoais será salvo.\n"
            "Por padrão usa o mesmo nome com sufixo '_limpo'."))
        r3 = QHBoxLayout(); r3.setSpacing(8)
        self.e_out = DropLineEdit("Caminho de saída…")
        self.e_out.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        r3.addWidget(self.e_out, stretch=1)
        b_out = QPushButton("Salvar em")
        b_out.setFixedWidth(90); b_out.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        b_out.clicked.connect(self._browse_out); r3.addWidget(b_out)
        lay3.addLayout(r3)
        row_mid.addWidget(p3)
        root.addLayout(row_mid)

        # ── Ação ─────────────────────────────────────────────────────────────
        p4 = panel(accent=True); lay4 = QVBoxLayout(p4)
        lay4.setContentsMargins(14,14,14,14); lay4.setSpacing(10)
        lay4.addWidget(tag_row("Ação de execução", green=True))
        dry_row = QHBoxLayout(); dry_row.setSpacing(6)
        self.chk_dry = QCheckBox("  Modo Dry-Run — apenas escanear, não modificar")
        dry_row.addWidget(self.chk_dry)
        dry_row.addWidget(faq_btn(
            "Modo de teste: escaneia o arquivo e mostra o que seria removido,\n"
            "sem modificar nada. Ideal para verificar antes de processar em lote."))
        dry_row.addStretch()
        lay4.addLayout(dry_row)

        row_act = QHBoxLayout(); row_act.setSpacing(10)
        self.btn_run = QPushButton("  REMOVER DADOS PESSOAIS")
        self.btn_run.setObjectName("btn_primary"); self.btn_run.setMinimumHeight(46)
        self.btn_run.clicked.connect(self._run); row_act.addWidget(self.btn_run)
        lay4.addLayout(row_act)

        self.progress = QProgressBar(); self.progress.setRange(0, 0)
        self.progress.setVisible(False); self.progress.setFixedHeight(8)
        lay4.addWidget(self.progress)
        self.lbl_status = status_label(); lay4.addWidget(self.lbl_status)
        root.addWidget(p4)
        root.addStretch()

    def _browse_in(self):
        p, _ = QFileDialog.getOpenFileName(self, "Selecionar PDF", "", "PDFs (*.pdf)")
        if p: self.e_in.setText(p); self._auto_out(p)

    def _auto_out(self, p):
        cleaned = clean_filename(p)
        needs_rename = cleaned != p
        # Mostra preview de rename se houver diferença
        if needs_rename:
            self.lbl_rename_preview.setText(
                f"→  {os.path.basename(cleaned)}")
            self.chk_rename.setChecked(True)   # sugere marcar rename automaticamente
        else:
            self.lbl_rename_preview.setText("")
            self.chk_rename.setChecked(False)
        # Output padrão = sobrescrever o original (ou nome limpo se rename ativo)
        self.e_out.setText(cleaned if self.chk_rename.isChecked() else p)

    def _on_rename_toggle(self):
        p = self.e_in.text().strip()
        if not p: return
        self.e_out.setText(clean_filename(p) if self.chk_rename.isChecked() else p)

    def _browse_out(self):
        p, _ = QFileDialog.getSaveFileName(self, "Salvar PDF", "", "PDFs (*.pdf)")
        if p: self.e_out.setText(p)

    def _toggle_pw(self):
        self._pw_vis = not self._pw_vis
        self.e_pw.setEchoMode(QLineEdit.EchoMode.Normal if self._pw_vis else QLineEdit.EchoMode.Password)
        self.btn_eye.setText("OCULTAR" if self._pw_vis else "EXIBIR")

    def _set_st(self, txt, color=C_SUB):
        self.lbl_status.setText(txt); self.lbl_status.setStyleSheet(f"color:{color}; font-size:12px;")

    def _run(self):
        inp=self.e_in.text().strip(); out=self.e_out.text().strip()
        pw=self.e_pw.text(); dry=self.chk_dry.isChecked()
        if not inp: return self._set_st("Selecione o arquivo PDF de entrada.", C_RED)
        if not os.path.isfile(inp): return self._set_st("Arquivo não encontrado.", C_RED)
        if not dry and not out: return self._set_st("Informe o caminho de saída.", C_RED)
        self.btn_run.setEnabled(False); self.progress.setVisible(True)
        self._set_st("Processando…", C_SUB)
        self._worker = SingleWorker(inp, out, pw, dry, self.cfg.get("verify_output", True))
        self._worker.log_sig.connect(self._pwin().append_log)
        self._worker.finished_sig.connect(self._on_done)
        self._worker.error_sig.connect(self._on_err)
        self._worker.start()

    def _pwin(self):
        w = self.parent()
        while w and not isinstance(w, MainWindow): w = w.parent()
        return w

    def _on_done(self, stats):
        self.progress.setVisible(False); self.btn_run.setEnabled(True)
        n = stats["changes"]
        if stats["dry_run"]: self._set_st(f"[DRY-RUN] {n} item(s) encontrado(s). Arquivo não modificado.", C_PURPLE)
        else:
            self._set_st(f"✔  Concluído! {n} item(s) removido(s).", C_GREEN)
            add_history({"timestamp": datetime.now().isoformat(), "input": self.e_in.text(),
                "output": self.e_out.text(), "dry_run": False, "changes": n, "valid": stats["valid"]})

    def _on_err(self, msg):
        self.progress.setVisible(False); self.btn_run.setEnabled(True)
        self._set_st(f"✘  {msg}", C_RED); self.switch_logs.emit()


class PageQueue(QWidget):
    switch_logs = pyqtSignal(); refresh_history = pyqtSignal()

    def __init__(self, cfg):
        super().__init__(); self.cfg=cfg; self._items=[]
        self._cancel_flag=__import__("threading").Event(); self._worker=None; self._pw_vis=False; self._build()

    def _build(self):
        # Outer: scroll area wraps everything so nada fica cortado
        outer = QVBoxLayout(self); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        root = QVBoxLayout(inner); root.setContentsMargins(28,20,28,16); root.setSpacing(10)
        scroll.setWidget(inner); outer.addWidget(scroll)

        # Entrada
        p1 = panel(); l1 = QVBoxLayout(p1); l1.setContentsMargins(14,12,14,14); l1.setSpacing(8)
        l1.addWidget(tag_row("Pasta de entrada",
            "Pasta que contém os PDFs a serem processados.\n"
            "Ative 'Incluir subpastas' para varrer também as subpastas recursivamente.\n"
            "Suporta arrastar e soltar."))
        r1 = QHBoxLayout(); r1.setSpacing(8)
        self.e_in = DropLineEdit("Selecione ou arraste a pasta aqui…", folder=True)
        r1.addWidget(self.e_in)
        b1 = QPushButton("Escolher Pasta"); b1.setObjectName("btn_accent"); b1.setFixedWidth(130)
        b1.clicked.connect(self._browse_in); r1.addWidget(b1)
        l1.addLayout(r1)
        ro = QHBoxLayout(); ro.setSpacing(8)
        self.chk_sub = QCheckBox("  Incluir subpastas"); self.chk_sub.setChecked(True)
        ro.addWidget(self.chk_sub)
        ro.addWidget(faq_btn("Quando ativo, busca PDFs em todas as subpastas recursivamente.\nDesative para processar apenas a pasta raiz."))
        self.chk_q_rename = QCheckBox("  Renomear arquivos")
        self.chk_q_rename.setChecked(True)
        ro.addWidget(self.chk_q_rename)
        ro.addWidget(faq_btn(
            "Remove caracteres especiais dos nomes dos arquivos ao processar:\n"
            "+  →  espaço,  %20  →  espaço, etc.\n"
            "O arquivo original é substituído."))
        ro.addStretch()
        self.lbl_found = QLabel("Nenhuma pasta escaneada.")
        self.lbl_found.setStyleSheet(f"color:{C_MUTED}; font-size:11px; background:transparent;")
        ro.addWidget(self.lbl_found)
        self.btn_scan = QPushButton("  Escanear PDFs"); self.btn_scan.setObjectName("btn_scan")
        self.btn_scan.clicked.connect(self._scan); ro.addWidget(self.btn_scan)
        l1.addLayout(ro); root.addWidget(p1)

        # Saída + Senha
        row2 = QHBoxLayout(); row2.setSpacing(10)
        p2 = panel(); l2 = QVBoxLayout(p2); l2.setContentsMargins(14,12,14,14); l2.setSpacing(8)
        l2.addWidget(tag_row("Pasta de saída  (vazio = ao lado do original)",
            "Se vazio, salva o PDF limpo ao lado do original com o sufixo configurado.\n"
            "Se preenchido, recria a mesma estrutura de subpastas no destino."))
        r2 = QHBoxLayout(); r2.setSpacing(8)
        self.e_out = DropLineEdit("Deixe vazio para salvar ao lado do original…", folder=True)
        self.e_out.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        r2.addWidget(self.e_out, stretch=1)
        b2 = QPushButton("Procurar"); b2.setFixedWidth(90)
        b2.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        b2.clicked.connect(self._browse_out); r2.addWidget(b2)
        l2.addLayout(r2); row2.addWidget(p2)

        p3 = panel(); l3 = QVBoxLayout(p3); l3.setContentsMargins(14,12,14,14); l3.setSpacing(8)
        l3.addWidget(tag_row("Senha (mesma para todos)",
            "Se os PDFs foram protegidos com senha, insira aqui.\n"
            "A mesma senha será usada para todos os arquivos da fila.\n"
            "Os arquivos de saída serão salvos sem senha."))
        r3 = QHBoxLayout(); r3.setSpacing(6)
        self.e_pw = QLineEdit(); self.e_pw.setPlaceholderText("Opcional")
        self.e_pw.setEchoMode(QLineEdit.EchoMode.Password)
        r3.addWidget(self.e_pw)
        self.btn_eye_q = QPushButton("EXIBIR"); self.btn_eye_q.setObjectName("btn_eye")
        self.btn_eye_q.clicked.connect(self._toggle_pw); r3.addWidget(self.btn_eye_q)
        l3.addLayout(r3); row2.addWidget(p3, stretch=1); row2.setStretch(0, 2)
        root.addLayout(row2)

        # Fila
        p4 = panel(); l4 = QVBoxLayout(p4); l4.setContentsMargins(14,12,14,14); l4.setSpacing(8)
        l4.addWidget(tag_row("Fila de arquivos",
            "Lista de todos os PDFs encontrados na pasta.\n"
            "O status de cada arquivo é atualizado em tempo real durante o processamento."))
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["ARQUIVO", "STATUS"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 160); self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True); self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(200)
        l4.addWidget(self.table); root.addWidget(p4)

        # Ação
        p5 = panel(accent=True); l5 = QVBoxLayout(p5); l5.setContentsMargins(14,12,14,14); l5.setSpacing(8)
        l5.addWidget(tag_row("Ação de execução", green=True))
        dry_row = QHBoxLayout(); dry_row.setSpacing(6)
        self.chk_dry = QCheckBox("  Modo Dry-Run — escanear sem modificar")
        dry_row.addWidget(self.chk_dry)
        dry_row.addWidget(faq_btn(
            "Modo de teste: escaneia todos os arquivos e mostra o que seria removido,\n"
            "sem modificar nenhum PDF. Use antes de processar uma fila grande."))
        dry_row.addStretch(); l5.addLayout(dry_row)
        rb = QHBoxLayout(); rb.setSpacing(10)
        self.btn_start = QPushButton("  ▶  PROCESSAR FILA")
        self.btn_start.setObjectName("btn_primary"); self.btn_start.setMinimumHeight(44)
        self.btn_start.setEnabled(False); self.btn_start.clicked.connect(self._start); rb.addWidget(self.btn_start)
        self.btn_cancel = QPushButton("  ■  PARAR"); self.btn_cancel.setObjectName("btn_cancel")
        self.btn_cancel.setEnabled(False); self.btn_cancel.setFixedWidth(120)
        self.btn_cancel.clicked.connect(self._cancel); rb.addWidget(self.btn_cancel)
        l5.addLayout(rb)
        self.progress = QProgressBar(); self.progress.setRange(0,1000); self.progress.setValue(0)
        self.progress.setObjectName("prog_green"); self.progress.setFixedHeight(8)
        l5.addWidget(self.progress)
        self.lbl_status = status_label(); l5.addWidget(self.lbl_status)
        root.addWidget(p5)
        root.addStretch()

    def _browse_in(self):
        p = QFileDialog.getExistingDirectory(self, "Selecionar pasta com PDFs")
        if p: self.e_in.setText(p)
    def _browse_out(self):
        p = QFileDialog.getExistingDirectory(self, "Selecionar pasta de saída")
        if p: self.e_out.setText(p)
    def _toggle_pw(self):
        self._pw_vis = not self._pw_vis
        self.e_pw.setEchoMode(QLineEdit.EchoMode.Normal if self._pw_vis else QLineEdit.EchoMode.Password)
        self.btn_eye_q.setText("OCULTAR" if self._pw_vis else "EXIBIR")

    def _scan(self):
        inp = self.e_in.text().strip()
        if not inp or not os.path.isdir(inp):
            self.lbl_found.setText("Pasta inválida."); self.lbl_found.setStyleSheet(f"color:{C_RED}; font-size:11px;"); return
        out_dir   = self.e_out.text().strip() or None
        do_rename = self.chk_q_rename.isChecked()
        pdfs = []
        if self.chk_sub.isChecked():
            for root, _, files in os.walk(inp):
                for f in sorted(files):
                    if f.lower().endswith(".pdf"): pdfs.append(os.path.join(root, f))
        else:
            pdfs = sorted(os.path.join(inp, f) for f in os.listdir(inp)
                if f.lower().endswith(".pdf") and os.path.isfile(os.path.join(inp, f)))
        self._items.clear(); self.table.setRowCount(0)
        for pdf_path in pdfs:
            rel = os.path.relpath(pdf_path, inp)
            if out_dir:
                # Pasta de saída explícita: recria estrutura, aplicando rename se pedido
                rel_out = os.path.relpath(clean_filename(pdf_path), os.path.dirname(pdf_path)) \
                          if do_rename else rel
                out_path = os.path.join(out_dir, os.path.dirname(rel), os.path.basename(rel_out))
            else:
                # Sem pasta de saída: sobrescreve no lugar (com rename se pedido)
                out_path = clean_filename(pdf_path) if do_rename else pdf_path
            self._items.append({"input": pdf_path, "output": out_path, "rel": rel})
            r = self.table.rowCount(); self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(rel))
            si = QTableWidgetItem("⏳ Aguardando"); si.setForeground(QColor(C_MUTED))
            self.table.setItem(r, 1, si)
        n = len(pdfs)
        if n:
            self.lbl_found.setText(f"{n} PDF(s) encontrado(s)."); self.lbl_found.setStyleSheet(f"color:{C_GREEN}; font-size:11px; background:transparent;")
            self.btn_start.setEnabled(True)
        else:
            self.lbl_found.setText("Nenhum PDF encontrado."); self.lbl_found.setStyleSheet(f"color:{C_RED}; font-size:11px; background:transparent;")
            self.btn_start.setEnabled(False)
        self.progress.setValue(0); self.lbl_status.setText("")

    def _start(self):
        if not self._items: return
        self._cancel_flag.clear()
        for r in range(self.table.rowCount()):
            i = self.table.item(r, 1); i.setText("⏳ Aguardando"); i.setForeground(QColor(C_MUTED))
        self.btn_start.setEnabled(False); self.btn_cancel.setEnabled(True); self.btn_scan.setEnabled(False)
        self.progress.setValue(0); self.lbl_status.setText("")
        self._worker = QueueWorker(self._items, self.e_pw.text(), self.chk_dry.isChecked(),
            self.cfg.get("verify_output", True), self._cancel_flag, self.cfg)
        self._worker.log_sig.connect(self._pwin().append_log)
        self._worker.item_sig.connect(self._on_item); self._worker.prog_sig.connect(self._on_prog)
        self._worker.status_sig.connect(self._on_status); self._worker.done_sig.connect(self._on_done)
        self._worker.start()

    def _cancel(self):
        self._cancel_flag.set(); self.btn_cancel.setEnabled(False)
        self.lbl_status.setText("Cancelando…"); self.lbl_status.setStyleSheet(f"color:{C_MUTED};")

    def _pwin(self):
        w = self.parent()
        while w and not isinstance(w, MainWindow): w = w.parent()
        return w

    def _on_item(self, row, text, color):
        i = self.table.item(row, 1)
        if i: i.setText(text); i.setForeground(QColor(color)); self.table.scrollToItem(i)
    def _on_prog(self, val): self.progress.setValue(int(val * 1000))
    def _on_status(self, text, color):
        self.lbl_status.setText(text); self.lbl_status.setStyleSheet(f"color:{color}; font-size:12px;")
    def _on_done(self, done, errors, total):
        self.btn_start.setEnabled(True); self.btn_cancel.setEnabled(False); self.btn_scan.setEnabled(True)
        self.refresh_history.emit()
        cancelled = self._cancel_flag.is_set()
        if cancelled: msg,color = f"Cancelado — {done} OK, {errors} erro(s).", C_MUTED
        elif errors == 0: msg,color = f"✔  Tudo pronto! {done} PDF(s) processado(s).", C_GREEN
        else: msg,color = f"Concluído com {errors} erro(s). {done}/{total} OK.", C_ACCENT
        self.lbl_status.setText(msg); self.lbl_status.setStyleSheet(f"color:{color}; font-size:13px;")
        if errors: self.switch_logs.emit()
        if self.cfg.get("notify_on_finish", True) and not cancelled: win_notify("PDF Sanitizer", msg)


class PageHistory(QWidget):
    def __init__(self):
        super().__init__(); self._build()
    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(28,20,28,20); root.setSpacing(12)
        p = panel(); l = QVBoxLayout(p); l.setContentsMargins(14,12,14,14); l.setSpacing(10)
        top = QHBoxLayout()
        top.addWidget(tag("Histórico de processamentos"))
        top.addStretch()
        br = QPushButton("Atualizar"); br.clicked.connect(self.refresh); top.addWidget(br)
        bc = QPushButton("Limpar"); bc.setObjectName("btn_danger"); bc.clicked.connect(self._clear); top.addWidget(bc)
        l.addLayout(top)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["DATA / HORA","ARQUIVO","MODO","ITENS","RESULTADO"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(0,155); self.table.setColumnWidth(2,90); self.table.setColumnWidth(3,70); self.table.setColumnWidth(4,100)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True); self.table.verticalHeader().setVisible(False)
        l.addWidget(self.table); root.addWidget(p)
        self.refresh()
    def refresh(self):
        self.table.setRowCount(0)
        for e in reversed(load_history()[-300:]):
            r = self.table.rowCount(); self.table.insertRow(r)
            ts = e.get("timestamp","")[:16].replace("T"," ")
            fname = os.path.basename(e.get("input",""))
            modo = "Dry-Run" if e.get("dry_run") else "Remover"
            res = "✔  OK" if e.get("valid") else "✘  Erro"
            color = C_GREEN if e.get("valid") else C_RED
            for col, val in enumerate([ts, fname, modo, str(e.get("changes",0)), res]):
                item = QTableWidgetItem(val)
                if col == 4: item.setForeground(QColor(color))
                self.table.setItem(r, col, item)
    def _clear(self): _save_history([]); self.refresh()


class PageSettings(QWidget):
    def __init__(self, cfg):
        super().__init__(); self.cfg=cfg; self._build()
    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(28,20,28,20); root.setSpacing(12)
        row = QHBoxLayout(); row.setSpacing(12)
        p1 = panel(); l1 = QVBoxLayout(p1); l1.setContentsMargins(14,12,14,14); l1.setSpacing(10)
        l1.addWidget(tag("Configurações gerais"))
        l1.addWidget(field_label("Sufixo do arquivo de saída"))
        self.e_suffix = QLineEdit(self.cfg.get("output_suffix","_limpo")); l1.addWidget(self.e_suffix)
        l1.addSpacing(4); l1.addWidget(hline()); l1.addSpacing(4)
        self.chk_notify = QCheckBox("  Notificação do Windows ao terminar fila")
        self.chk_notify.setChecked(self.cfg.get("notify_on_finish", True)); l1.addWidget(self.chk_notify)
        self.chk_verify = QCheckBox("  Verificar integridade do PDF após salvar")
        self.chk_verify.setChecked(self.cfg.get("verify_output", True)); l1.addWidget(self.chk_verify)
        l1.addStretch()
        self.btn_save = QPushButton("  SALVAR CONFIGURAÇÕES"); self.btn_save.setObjectName("btn_primary")
        self.btn_save.setMinimumHeight(42); self.btn_save.clicked.connect(self._save); l1.addWidget(self.btn_save)
        self.lbl_st = status_label(); l1.addWidget(self.lbl_st)
        row.addWidget(p1)
        root.addLayout(row); root.addStretch()
    def _save(self):
        self.cfg["output_suffix"] = self.e_suffix.text().strip() or "_limpo"
        self.cfg["notify_on_finish"] = self.chk_notify.isChecked()
        self.cfg["verify_output"] = self.chk_verify.isChecked()
        save_config(self.cfg)
        self.lbl_st.setText("✔  Configurações salvas."); self.lbl_st.setStyleSheet(f"color:{C_GREEN};")


class PageLogs(QWidget):
    def __init__(self):
        super().__init__(); self._build()
    def _build(self):
        root = QVBoxLayout(self); root.setContentsMargins(28,20,28,20); root.setSpacing(10)
        p = panel(); l = QVBoxLayout(p); l.setContentsMargins(14,12,14,14); l.setSpacing(8)
        top = QHBoxLayout()
        top.addWidget(tag("Terminal output (logs)"))
        top.addStretch()
        be = QPushButton("Exportar .txt"); be.clicked.connect(self._export); top.addWidget(be)
        bc = QPushButton("Limpar"); bc.clicked.connect(self._clear); top.addWidget(bc)
        l.addLayout(top)
        self.box = QTextEdit(); self.box.setReadOnly(True)
        self.box.setFont(QFont("Cascadia Code", 10))
        self.box.setMinimumHeight(300)
        l.addWidget(self.box)
        root.addWidget(p)
    def append(self, msg): self.box.append(msg)
    def _clear(self): self.box.clear()
    def _export(self):
        p, _ = QFileDialog.getSaveFileName(self, "Exportar logs", "", "Texto (*.txt)")
        if p:
            try:
                with open(p, "w", encoding="utf-8") as f: f.write(self.box.toPlainText())
            except Exception as e: self.append(f"[ERRO] {e}")


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN WINDOW
# ═══════════════════════════════════════════════════════════════════════════════

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.cfg = load_config()
        self.setWindowTitle("PDF Sanitizer")
        self.resize(920, 720)
        self.setMinimumSize(740, 580)
        self._build()

    def _build(self):
        root_w = QWidget(); self.setCentralWidget(root_w)
        root = QVBoxLayout(root_w); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ── Header ────────────────────────────────────────────────────────────
        header = QWidget(); header.setStyleSheet(f"background-color: {C_BG};")
        hl = QVBoxLayout(header); hl.setContentsMargins(0,24,0,0); hl.setSpacing(4)
        t = QLabel("PDF SANITIZER"); t.setObjectName("app_title")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t.setFont(QFont("Segoe UI", 26, QFont.Weight.Black))
        hl.addWidget(t)
        s = QLabel("Feito por Masuka  ·  Remove nome, e-mail e CPF injetados como watermark")
        s.setObjectName("app_sub"); s.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hl.addWidget(s)
        v = QLabel("v1.0"); v.setObjectName("app_version")
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hl.addWidget(v)
        hl.addSpacing(14)
        root.addWidget(header)

        # ── Tab bar ───────────────────────────────────────────────────────────
        tabbar = QWidget(); tabbar.setObjectName("tabbar")
        tb = QHBoxLayout(tabbar); tb.setContentsMargins(28,10,28,10); tb.setSpacing(8)
        tabs = [
            ("ARQUIVO ÚNICO", 0), ("FILA / LOTE", 1),
            ("HISTÓRICO", 2), ("CONFIGURAÇÕES", 3), ("LOGS", 4),
        ]
        self._tab_btns = []
        for label, idx in tabs:
            btn = QPushButton(label); btn.setProperty("class", "tab")
            btn.setFixedHeight(34); btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, i=idx: self._switch(i))
            tb.addWidget(btn); self._tab_btns.append(btn)
        tb.addStretch()
        root.addWidget(tabbar)
        root.addWidget(hline())

        # ── Pages ─────────────────────────────────────────────────────────────
        self.stack = QStackedWidget()
        self.pg_single   = PageSingle(self.cfg)
        self.pg_queue    = PageQueue(self.cfg)
        self.pg_history  = PageHistory()
        self.pg_settings = PageSettings(self.cfg)
        self.pg_logs     = PageLogs()
        for pg in (self.pg_single, self.pg_queue, self.pg_history, self.pg_settings, self.pg_logs):
            self.stack.addWidget(pg)
        self.pg_single.switch_logs.connect(lambda: self._switch(4))
        self.pg_queue.switch_logs.connect(lambda: self._switch(4))
        self.pg_queue.refresh_history.connect(self.pg_history.refresh)
        root.addWidget(self.stack)

        self._switch(0)

    def _switch(self, idx):
        self.stack.setCurrentIndex(idx)
        for i, btn in enumerate(self._tab_btns):
            btn.setProperty("active", "true" if i == idx else "false")
            btn.style().unpolish(btn); btn.style().polish(btn)

    def append_log(self, msg): self.pg_logs.append(msg)


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
