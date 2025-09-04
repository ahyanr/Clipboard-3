import customtkinter as ctk
from customtkinter import CTkImage
from tkinter import messagebox
import tkinter as tk
from PIL import Image
import clipboard  # atau pyperclip
from tkinter import Menu


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

app = ctk.CTk()
app.geometry("370x450")
app.title("Clipboard")

clipboard_history = []
pinned_items = []
clipboard_blacklist = []

PINNED_BG = "#FFA500"  # Warna oranye terang
PINNED_FG = "#000000"  # Warna teks hitam


# ======== Fungsi Clipboard ========
def refresh_clipboard():
    try:
        current_content = clipboard.paste()
        if current_content and \
           current_content.strip() != "" and \
           current_content not in clipboard_blacklist and \
           (not clipboard_history or clipboard_history[-1] != current_content):
            clipboard_history.append(current_content)
            update_clipboard_display()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to access clipboard: {e}")

def clear_all_history():
    if messagebox.askyesno("Confirm", "Are you sure you want to clear all clipboard history?"):
        clipboard_history.clear()
        pinned_items.clear()
        clipboard_blacklist.clear()
        clipboard.copy('')
        update_clipboard_display()

def copy_selected():
    selected = listbox.curselection()
    if selected:
        content = listbox.get(selected[0]).replace("📌 ", "")
        clipboard.copy(content)
        messagebox.showinfo("Copied", f"Copied: {content}")

def copy_all_except_pinned():
    unpinned = [item for item in clipboard_history if item not in pinned_items]
    if unpinned:
        all_text = "\n".join(unpinned)
        clipboard.copy(all_text)
        messagebox.showinfo("Copied", "Copied all unpinned content.")
    else:
        messagebox.showinfo("Info", "No unpinned content to copy.")

def delete_selected():
    selected = listbox.curselection()
    if selected:
        index = selected[0]
        item_text = listbox.get(index)

        if item_text in clipboard_history:
            clipboard_history.remove(item_text)
        if item_text in pinned_items:
            pinned_items.remove(item_text)

        clipboard_blacklist.append(item_text)
        clipboard.copy('')  # Kosongkan clipboard
        update_clipboard_display()


def toggle_pin():
    selected = listbox.curselection()
    if selected:
        item_text = listbox.get(selected[0]).replace("📌 ", "")
        if item_text in pinned_items:
            pinned_items.remove(item_text)
        else:
            if item_text in clipboard_history:
                pinned_items.append(item_text)
        update_clipboard_display()

def update_clipboard_display():
    listbox.delete(0, tk.END)
    for idx, item in enumerate(pinned_items + [x for x in clipboard_history if x not in pinned_items]):
        listbox.insert(tk.END, item)
        if item in pinned_items:
            listbox.itemconfig(idx, {'bg': PINNED_BG, 'fg': PINNED_FG})
        else:
            listbox.itemconfig(idx, {'bg': '#1e1e1e', 'fg': 'white'})
            
            
# ======== Klik Kanan Context Menu ========
def show_context_menu(event):
    try:
        index = listbox.nearest(event.y)
        listbox.selection_clear(0, tk.END)
        listbox.selection_set(index)
        context_menu.tk_popup(event.x_root, event.y_root)
    finally:
        context_menu.grab_release()

context_menu = Menu(app, tearoff=0)
context_menu.add_command(label="Pin/Unpin", command=toggle_pin)
context_menu.add_command(label="Salin", command=copy_selected)
context_menu.add_command(label="Salin Semua (kecuali Pinned)", command=copy_all_except_pinned)
context_menu.add_command(label="Hapus", command=delete_selected)

# ========== TOP ICON TABS ==========
top_frame = ctk.CTkFrame(app, fg_color="transparent")
top_frame.pack(pady=10)

def toggle_pin_clipboard():
    toggle_pin()

def show_emoticon():
    messagebox.showinfo("Emoticon", "You selected a smiley!")

def show_gif():
    messagebox.showinfo("GIF", "GIF selected!")

def show_emoji():
    messagebox.showinfo("Emoji", "You selected :-) emoji!")

def show_character():
    messagebox.showinfo("Character", "You selected 文A!")

def show_history():
    if clipboard_history:
        messagebox.showinfo("Clipboard History", "\n".join(clipboard_history))
    else:
        messagebox.showinfo("Clipboard History", "No history available.")

try:
    icon_images = {
    "star": CTkImage(Image.open("C:\\Users\\ahyanr\\Desktop\\Clipboard 2\\star.png"), size=(24, 24)),
    "smile": CTkImage(Image.open("C:\\Users\\ahyanr\\Desktop\\Clipboard 2\\smile.png"), size=(24, 24)),
    "gif": CTkImage(Image.open("C:\\Users\\ahyanr\\Desktop\\Clipboard 2\\gif.png"), size=(24, 24)),
    "emoji": CTkImage(Image.open("C:\\Users\\ahyanr\\Desktop\\Clipboard 2\\emoji.png"), size=(24, 24)),
    "trash": CTkImage(Image.open("C:\\Users\\ahyanr\\Desktop\\Clipboard 2\\trash.png"), size=(24, 24)),
    "clipboard": CTkImage(Image.open("C:\\Users\\ahyanr\\Desktop\\Clipboard 2\\clipboard.png"), size=(24, 24))
    }

    
except FileNotFoundError as e:
    messagebox.showerror("Image Error", str(e))
    app.destroy()    

icon_actions = {
    "star": toggle_pin_clipboard,
    "smile": show_emoticon,
    "gif": show_gif,
    "emoji": show_emoji,
    "trash": clear_all_history,
    "clipboard": show_history
}

for icon, action in icon_actions.items():
    ctk.CTkButton(
        top_frame,
        image=icon_images[icon],
        text="",
        width=50,
        height=40,
        fg_color="#2b2b2b",
        hover_color="#3a3a3a",
        command=action
    ).pack(side="left", padx=5)


# ========== CLIPBOARD DISPLAY LIST ==========
listbox_frame = ctk.CTkFrame(app)
listbox_frame.pack(pady=10, padx=10, fill="both", expand=True)

scrollbar = tk.Scrollbar(listbox_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

listbox = tk.Listbox(listbox_frame, yscrollcommand=scrollbar.set, font=("Segoe UI", 12), bg="#1e1e1e", fg="white",
                     selectbackground="#3a3a3a", border=0, highlightthickness=0)
listbox.pack(fill="both", expand=True)
listbox.bind("<Button-3>", show_context_menu)

scrollbar.config(command=listbox.yview)


# ========== REFRESH OTOMATIS TIAP 2 DETIK ==========
def periodic_check():
    refresh_clipboard()
    app.after(2000, periodic_check)

app.after(1000, periodic_check)
app.mainloop()
