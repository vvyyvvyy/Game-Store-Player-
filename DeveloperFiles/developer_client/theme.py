import tkinter as tk
from tkinter import ttk

# Color Palette
BG_COLOR = "#2C3E50"      # Dark Slate Blue (Main Background)
FG_COLOR = "#ECF0F1"      # White Smoke (Text)
BTN_PRIMARY = "#3498DB"   # Blue (Primary Actions)
BTN_SECONDARY = "#95A5A6" # Grey (Secondary Actions)
BTN_SUCCESS = "#27AE60"   # Green (Success/Upload/Download)
BTN_TEXT = "white"
ENTRY_BG = "#34495E"      # Darker Slate (Input Fields)
ENTRY_FG = "white"
HEADER_FG = "#F1C40F"     # Gold (Headers)

# Fonts
FONT_MAIN = ("Helvetica", 12)
FONT_HEADER = ("Helvetica", 18, "bold")
FONT_SMALL = ("Helvetica", 10)

def setup_style():
    style = ttk.Style()
    try:
        style.theme_use('clam')
    except tk.TclError:
        pass # Fallback if clam is not available

    # General
    style.configure(".", background=BG_COLOR, foreground=FG_COLOR, font=FONT_MAIN)
    style.configure("TFrame", background=BG_COLOR)
    style.configure("TLabel", background=BG_COLOR, foreground=FG_COLOR)
    style.configure("TEntry", fieldbackground=ENTRY_BG, foreground=ENTRY_FG)
    
    # Buttons
    style.configure("TButton", font=FONT_MAIN, padding=5, borderwidth=0)
    
    style.configure("Primary.TButton", background=BTN_PRIMARY, foreground=BTN_TEXT)
    style.map("Primary.TButton", background=[("active", "#2980B9")])
    
    style.configure("Secondary.TButton", background=BTN_SECONDARY, foreground=BTN_TEXT)
    style.map("Secondary.TButton", background=[("active", "#7F8C8D")])
    
    style.configure("Success.TButton", background=BTN_SUCCESS, foreground=BTN_TEXT)
    style.map("Success.TButton", background=[("active", "#219150")])

    # Treeview
    style.configure("Treeview", 
                    background=ENTRY_BG, 
                    foreground=ENTRY_FG, 
                    fieldbackground=ENTRY_BG,
                    font=FONT_MAIN,
                    rowheight=30)
    style.configure("Treeview.Heading", 
                    background=BTN_PRIMARY, 
                    foreground="white", 
                    font=FONT_MAIN)
    style.map("Treeview", background=[("selected", BTN_SUCCESS)])
