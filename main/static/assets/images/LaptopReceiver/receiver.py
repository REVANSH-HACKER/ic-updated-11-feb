###!/usr/bin/env python3
"""
Family Screen Share - Laptop Receiver
Receives and displays phone screen on laptop
"""

import socket
import threading
import time
import struct
import cv2
import numpy as np
import zlib
import os
import json
from tkinter import *
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk


class FileManagerWindow:
    """Separate window for file browser with TreeView"""
    def __init__(self, parent, receiver):
        self.receiver = receiver
        self.window = Toplevel(parent)
        self.window.title("📁 Phone File Manager")
        self.window.geometry("800x600")
        # Ensure a clean user-facing title
        try:
            self.window.title("Remote File Manager")
        except Exception:
            pass
        self.window.configure(bg='#2A2A2A')

        # Current path tracking
        self.current_path = "/"
        self.files_data = []

        # Setup GUI
        self.setup_gui()

        # Prevent window close from destroying, just hide
        self.window.protocol("WM_DELETE_WINDOW", self.hide)

    def setup_gui(self):
        # Top frame for path and navigation
        top_frame = Frame(self.window, bg='#2A2A2A', height=60)
        top_frame.pack(fill=X, padx=10, pady=10)

        # Back button
        self.back_btn = Button(top_frame,
                              text="⬅️ Back",
                              font=('Arial', 10, 'bold'),
                              bg='#FF9800',
                              fg='white',
                              command=self.go_back,
                              width=8)
        self.back_btn.pack(side=LEFT, padx=5)

        # Current path label
        self.path_label = Label(top_frame,
                               text=f"Path: /",
                               font=('Courier', 11),
                               bg='#2A2A2A',
                               fg='#00FF00',
                               anchor=W)
        self.path_label.pack(side=LEFT, fill=X, expand=True, padx=10)
        # Breadcrumb container (clickable path segments)
        self.breadcrumb_frame = Frame(self.window, bg='#2A2A2A')
        self.breadcrumb_frame.pack(fill=X, padx=10)

        # Refresh button
        refresh_btn = Button(top_frame,
                            text="🔄",
                            font=('Arial', 10, 'bold'),
                            bg='#4CAF50',
                            fg='white',
                            command=self.refresh,
                            width=3)
        refresh_btn.pack(side=RIGHT, padx=5)

        # TreeView frame with scrollbar
        tree_frame = Frame(self.window, bg='#2A2A2A')
        tree_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)

        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")

        # TreeView
        self.tree = ttk.Treeview(tree_frame,
                                 columns=("size", "type"),
                                 show="tree headings",
                                 yscrollcommand=vsb.set,
                                 xscrollcommand=hsb.set)

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        # Configure columns
        self.tree.heading("#0", text="Name", anchor=W)
        self.tree.heading("size", text="Size", anchor=E)
        self.tree.heading("type", text="Type", anchor=W)

        self.tree.column("#0", width=400, minwidth=200)
        self.tree.column("size", width=120, minwidth=80)
        self.tree.column("type", width=80, minwidth=60)

        # Grid layout
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

        # Bind double-click
        self.tree.bind('<Double-1>', self.on_double_click)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        # Context menu on right click
        try:
            self.tree.bind('<Button-3>', self.on_right_click)
        except Exception:
            pass

        # Bottom frame for buttons
        btn_frame = Frame(self.window, bg='#2A2A2A', height=80)
        btn_frame.pack(fill=X, padx=10, pady=10)

        # File operation buttons
        self.download_btn = Button(btn_frame,
                                   text="⬇️ Download",
                                   font=('Arial', 11, 'bold'),
                                   bg='#2196F3',
                                   fg='white',
                                   command=self.download_file,
                                   width=12,
                                   state=DISABLED)
        self.download_btn.pack(side=LEFT, padx=5)

        self.upload_btn = Button(btn_frame,
                                text="⬆️ Upload",
                                font=('Arial', 11, 'bold'),
                                bg='#4CAF50',
                                fg='white',
                                command=self.upload_file,
                                width=12)
        self.upload_btn.pack(side=LEFT, padx=5)

        self.delete_btn = Button(btn_frame,
                                text="🗑️ Delete",
                                font=('Arial', 11, 'bold'),
                                bg='#F44336',
                                fg='white',
                                command=self.delete_file,
                                width=12,
                                state=DISABLED)
        self.delete_btn.pack(side=LEFT, padx=5)

        self.rename_btn = Button(btn_frame,
                                text="✏️ Rename",
                                font=('Arial', 11, 'bold'),
                                bg='#FF9800',
                                fg='white',
                                command=self.rename_file,
                                width=12,
                                state=DISABLED)
        self.rename_btn.pack(side=LEFT, padx=5)

        self.mkdir_btn = Button(btn_frame,
                               text="📁 New Folder",
                               font=('Arial', 11, 'bold'),
                               bg='#9C27B0',
                               fg='white',
                               command=self.create_folder,
                               width=12)
        self.mkdir_btn.pack(side=LEFT, padx=5)

        # Lightweight status bar and context menu
        try:
            self.status_var = StringVar(value="")
            self.status_label = Label(self.window, textvariable=self.status_var,
                                      font=('Arial', 9), bg='#2A2A2A', fg='#CFCFCF', anchor=W)
            self.status_label.pack(fill=X, padx=10, pady=(0, 8))
        except Exception:
            pass
        try:
            self.context_menu = Menu(self.window, tearoff=0)
        except Exception:
            self.context_menu = None

    def show(self):
        """Show the file manager window"""
        try:
            # Ensure polished labels/icons when window opens
            self.window.title("Remote File Manager")
            self.back_btn.config(text="⬆ Up")
            self.download_btn.config(text="Download")
            self.upload_btn.config(text="Upload")
            self.delete_btn.config(text="Delete")
            self.rename_btn.config(text="Rename")
            self.mkdir_btn.config(text="New Folder")
        except Exception:
            pass
        self.window.deiconify()
        self.window.lift()
        self.refresh()

    def hide(self):
        """Hide the file manager window"""
        self.window.withdraw()

    def refresh(self):
        """Request current directory listing from phone"""
        try:
            if hasattr(self, 'status_var'):
                self.status_var.set("Loading…")
        except Exception:
            pass
        self.receiver.request_file_listing(self.current_path)

    def update_breadcrumbs(self, path):
        """Render clickable breadcrumb path"""
        try:
            frame = getattr(self, 'breadcrumb_frame', None)
            if not frame:
                return
            for w in frame.winfo_children():
                w.destroy()
            parts = [p for p in path.strip('/').split('/') if p]

            def add(label, target):
                lbl = Label(frame, text=label, fg='#00FF00', bg='#2A2A2A', cursor='hand2', font=('Courier', 11))
                lbl.bind('<Button-1>', lambda e, p=target: self.navigate_to(p))
                lbl.pack(side=LEFT)

            add('Root', '/')
            curr = ''
            for seg in parts:
                Label(frame, text=' / ', fg='#888', bg='#2A2A2A', font=('Courier', 11)).pack(side=LEFT)
                curr = curr + '/' + seg if curr else '/' + seg
                add(seg, curr)
        except Exception:
            pass

    def navigate_to(self, target_path):
        self.current_path = target_path
        self.refresh()

    def update_listing(self, data):
        """Update TreeView with file listing from phone"""
        try:
            current_path = data.get('current_path', '/')
            files = data.get('files', [])

            self.current_path = current_path
            self.files_data = files

            # Update path label
            self.path_label.config(text=f"Path: {current_path}")

            # Clear tree
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Add back button (..) if not at root
            if current_path != "/" and current_path != "":
                self.tree.insert("", 0, text="📁 ..", values=("", "Folder"), tags=("parent",))

            # Add files and folders
            for file_info in files:
                name = file_info['name']
                is_dir = file_info['is_directory']

                # Icon
                icon = "📁" if is_dir else "📄"

                # Size
                if is_dir:
                    item_count = file_info.get('item_count', 0)
                    size_str = f"{item_count} items"
                else:
                    size_bytes = file_info.get('size', 0)
                    if size_bytes < 1024:
                        size_str = f"{size_bytes} B"
                    elif size_bytes < 1024 * 1024:
                        size_str = f"{size_bytes/1024:.1f} KB"
                    elif size_bytes < 1024 * 1024 * 1024:
                        size_str = f"{size_bytes/1024/1024:.1f} MB"
                    else:
                        size_str = f"{size_bytes/1024/1024/1024:.2f} GB"

                # Type
                type_str = "Folder" if is_dir else "File"

                # Insert into tree with clean text icons
                display_icon = "📁" if is_dir else "📄"
                self.tree.insert("", END, text=f"{display_icon} {name}",
                               values=(size_str, type_str),
                               tags=("directory" if is_dir else "file",))

        except Exception as e:
            print(f"Error updating file listing: {e}")
            import traceback
            traceback.print_exc()

        # Clear loading status if present
        try:
            if hasattr(self, 'status_var'):
                self.status_var.set("")
        except Exception:
            pass

    def on_double_click(self, event):
        """Handle double-click to open folders"""
        selection = self.tree.selection()
        if not selection:
            return

        item = selection[0]
        item_text = self.tree.item(item, "text")
        item_tags = self.tree.item(item, "tags")

        # Handle back button
        if "parent" in item_tags:
            self.go_back()
            return

        # Handle folder navigation
        if "directory" in item_tags:
            # Extract folder name (remove icon)
            folder_name = item_text.split(" ", 1)[1] if " " in item_text else item_text
            self.open_folder(folder_name)
        else:
            # Default action for files: download
            self.download_file()

    def on_right_click(self, event):
        """Show context menu on right-click"""
        try:
            row_id = self.tree.identify_row(event.y)
            if row_id:
                self.tree.selection_set(row_id)

            if not hasattr(self, 'context_menu') or self.context_menu is None:
                self.context_menu = Menu(self.window, tearoff=0)

            self.context_menu.delete(0, END)
            file_path, is_dir = self.get_selected_file()

            if file_path:
                if is_dir:
                    self.context_menu.add_command(label="Open", command=self.open_selected)
                else:
                    self.context_menu.add_command(label="Download", command=self.download_file)
                self.context_menu.add_separator()
                self.context_menu.add_command(label="Rename", command=self.rename_file)
                self.context_menu.add_command(label="Delete", command=self.delete_file)

            self.context_menu.add_separator()
            self.context_menu.add_command(label="New Folder", command=self.create_folder)
            self.context_menu.add_command(label="Upload Here", command=self.upload_file)

            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            try:
                self.context_menu.grab_release()
            except Exception:
                pass

    def open_selected(self):
        file_path, is_dir = self.get_selected_file()
        if is_dir and file_path:
            folder_name = os.path.basename(file_path)
            self.open_folder(folder_name)
        else:
            # Default action for files: download
            self.download_file()

    def on_select(self, event):
        """Handle selection to enable/disable buttons"""
        selection = self.tree.selection()
        if not selection:
            self.download_btn.config(state=DISABLED)
            self.delete_btn.config(state=DISABLED)
            self.rename_btn.config(state=DISABLED)
            return

        item = selection[0]
        item_tags = self.tree.item(item, "tags")

        # Don't enable for parent (..)
        if "parent" in item_tags:
            self.download_btn.config(state=DISABLED)
            self.delete_btn.config(state=DISABLED)
            self.rename_btn.config(state=DISABLED)
            return

        # Enable buttons for files and folders
        if "file" in item_tags:
            self.download_btn.config(state=NORMAL)
            self.delete_btn.config(state=NORMAL)
            self.rename_btn.config(state=NORMAL)
        elif "directory" in item_tags:
            self.download_btn.config(state=DISABLED)  # Can't download folders yet
            self.delete_btn.config(state=NORMAL)
            self.rename_btn.config(state=NORMAL)

    def open_folder(self, folder_name):
        """Navigate into a folder"""
        # Build new path
        if self.current_path.endswith('/'):
            new_path = self.current_path + folder_name
        else:
            new_path = self.current_path + '/' + folder_name

        self.current_path = new_path
        self.refresh()

    def go_back(self):
        """Go to parent directory"""
        if self.current_path == "/" or self.current_path == "":
            return

        # Get parent path
        parent_path = '/'.join(self.current_path.rstrip('/').split('/')[:-1])
        if not parent_path:
            parent_path = "/"

        self.current_path = parent_path
        self.refresh()

    def get_selected_file(self):
        """Get the selected file name and info"""
        selection = self.tree.selection()
        if not selection:
            return None, None

        item = selection[0]
        item_text = self.tree.item(item, "text")
        item_tags = self.tree.item(item, "tags")

        # Extract name (remove icon)
        file_name = item_text.split(" ", 1)[1] if " " in item_text else item_text

        # Build full path
        if self.current_path.endswith('/'):
            full_path = self.current_path + file_name
        else:
            full_path = self.current_path + '/' + file_name

        is_directory = "directory" in item_tags

        return full_path, is_directory

    def download_file(self):
        """Download selected file from phone"""
        file_path, is_dir = self.get_selected_file()
        if not file_path or is_dir:
            return

        # Ask where to save
        save_path = filedialog.asksaveasfilename(
            title="Save file as",
            initialfile=os.path.basename(file_path)
        )

        if save_path:
            try:
                if hasattr(self, 'status_var'):
                    self.status_var.set("Requesting download…")
            except Exception:
                pass
            self.receiver.download_file_from_phone(file_path, save_path)

    def upload_file(self):
        """Upload file to phone"""
        # Ask which file to upload
        file_path = filedialog.askopenfilename(title="Select file to upload")

        if file_path:
            file_name = os.path.basename(file_path)
            # Upload to current directory
            dest_path = self.current_path.rstrip('/') + '/' + file_name
            try:
                if hasattr(self, 'status_var'):
                    self.status_var.set("Uploading…")
            except Exception:
                pass
            self.receiver.upload_file_to_phone(file_path, dest_path)

    def delete_file(self):
        """Delete selected file/folder from phone"""
        file_path, is_dir = self.get_selected_file()
        if not file_path:
            return

        # Confirm deletion
        msg = f"Delete {'folder' if is_dir else 'file'}?\n\n{file_path}"
        if messagebox.askyesno("Confirm Delete", msg):
            try:
                if hasattr(self, 'status_var'):
                    self.status_var.set("Deleting…")
            except Exception:
                pass
            self.receiver.delete_file_on_phone(file_path)

    def rename_file(self):
        """Rename selected file/folder on phone"""
        file_path, is_dir = self.get_selected_file()
        if not file_path:
            return

        current_name = os.path.basename(file_path)
        parent_dir = os.path.dirname(file_path)

        # Ask for new name
        from tkinter import simpledialog
        new_name = simpledialog.askstring("Rename",
                                          f"New name for:\n{current_name}",
                                          initialvalue=current_name)

        if new_name and new_name != current_name:
            new_path = os.path.join(parent_dir, new_name).replace('\\', '/')
            try:
                if hasattr(self, 'status_var'):
                    self.status_var.set("Renaming…")
            except Exception:
                pass
            self.receiver.rename_file_on_phone(file_path, new_path)

    def create_folder(self):
        """Create new folder on phone"""
        from tkinter import simpledialog
        folder_name = simpledialog.askstring("New Folder", "Folder name:")

        if folder_name:
            try:
                if hasattr(self, 'status_var'):
                    self.status_var.set("Creating folder…")
            except Exception:
                pass
            self.receiver.create_folder_on_phone(self.current_path, folder_name)


class PhoneScreenReceiver:
    def __init__(self):
        self.broadcast_port = 37020
        self.running = False
        self.connected = False
        self.stream_socket = None
        self.current_frame = None

        # Touch control variables
        self.current_mode = 0x01  # Track current mode
        self.phone_width = 1080  # Default phone screen width
        self.phone_height = 1920  # Default phone screen height
        self.last_frame_size = None  # Store actual frame dimensions

        # Swipe tracking variables
        self.swipe_start_x = None
        self.swipe_start_y = None
        self.swipe_start_display_x = None
        self.swipe_start_display_y = None
        self.is_swiping = False

        # File download tracking
        self.pending_download = None  # Save path chosen by user
        self.download_lock = threading.Lock()
        self.download_active = False
        self.download_expected = 0
        self.download_received = 0
        self.download_save_path = None
        self._download_fh = None

        # Create GUI
        self.root = Tk()
        self.root.title("Family Screen Share - Laptop Receiver")
        self.root.geometry("900x700")
        self.root.configure(bg='#1E1E1E')

        self.setup_gui()

        # File manager window (created but hidden)
        self.file_manager = None

    def setup_gui(self):
        # Top frame for controls
        control_frame = Frame(self.root, bg='#2A2A2A', height=100)
        control_frame.pack(fill=X, pady=10, padx=10)

        # Status label
        self.status_label = Label(control_frame,
                                 text="Click 'Search' to find phone",
                                 font=('Arial', 14),
                                 bg='#2A2A2A',
                                 fg='white')
        self.status_label.pack(pady=10)

        # Control buttons frame
        ctrl_frame = Frame(control_frame, bg='#2A2A2A')
        ctrl_frame.pack(pady=5)

        self.search_btn = Button(ctrl_frame,
                                text="🔍 Search for Phone",
                                font=('Arial', 11, 'bold'),
                                bg='#4CAF50',
                                fg='white',
                                command=self.start_discovery,
                                width=18,
                                height=2)
        self.search_btn.pack(side=LEFT, padx=5)

        self.direct_connect_btn = Button(ctrl_frame,
                                text="📱 Direct IP",
                                font=('Arial', 11, 'bold'),
                                bg='#FF9800',
                                fg='white',
                                command=self.connect_direct_ip,
                                width=15,
                                height=2)
        self.direct_connect_btn.pack(side=LEFT, padx=5)

        self.disconnect_btn = Button(ctrl_frame,
                                    text="⏹️ Disconnect",
                                    font=('Arial', 11, 'bold'),
                                    bg='#F44336',
                                    fg='white',
                                    command=self.disconnect,
                                    width=15,
                                    height=2,
                                    state=DISABLED)
        self.disconnect_btn.pack(side=LEFT, padx=5)

        # Mode switching buttons - 3 rows of 3
        mode_frame = Frame(control_frame, bg='#2A2A2A')
        mode_frame.pack(pady=5)

        # Row 1: Screen, Camera, GPS
        row1 = Frame(mode_frame, bg='#2A2A2A')
        row1.pack()

        self.screen_btn = Button(row1,
                                text="📺 Screen",
                                font=('Arial', 10, 'bold'),
                                bg='#2196F3',
                                fg='white',
                                command=lambda: self.switch_mode(0x01),
                                width=10,
                                height=1,
                                state=DISABLED)
        self.screen_btn.pack(side=LEFT, padx=3)

        self.camera_btn = Button(row1,
                                text="📹 Camera",
                                font=('Arial', 10, 'bold'),
                                bg='#9C27B0',
                                fg='white',
                                command=lambda: self.switch_mode(0x02),
                                width=10,
                                height=1,
                                state=DISABLED)
        self.camera_btn.pack(side=LEFT, padx=3)

        self.gps_btn = Button(row1,
                             text="📍 GPS",
                             font=('Arial', 10, 'bold'),
                             bg='#FF5722',
                             fg='white',
                             command=lambda: self.switch_mode(0x03),
                             width=10,
                             height=1,
                             state=DISABLED)
        self.gps_btn.pack(side=LEFT, padx=3)

        # Row 2: SMS, Photos, Status
        row2 = Frame(mode_frame, bg='#2A2A2A')
        row2.pack(pady=3)

        self.sms_btn = Button(row2,
                             text="💬 SMS",
                             font=('Arial', 10, 'bold'),
                             bg='#00BCD4',
                             fg='white',
                             command=lambda: self.switch_mode(0x04),
                             width=10,
                             height=1,
                             state=DISABLED)
        self.sms_btn.pack(side=LEFT, padx=3)

        self.photos_btn = Button(row2,
                                text="📸 Photos",
                                font=('Arial', 10, 'bold'),
                                bg='#FF9800',
                                fg='white',
                                command=lambda: self.switch_mode(0x05),
                                width=10,
                                height=1,
                                state=DISABLED)
        self.photos_btn.pack(side=LEFT, padx=3)

        self.status_btn = Button(row2,
                                text="🔋 Status",
                                font=('Arial', 10, 'bold'),
                                bg='#4CAF50',
                                fg='white',
                                command=lambda: self.switch_mode(0x06),
                                width=10,
                                height=1,
                                state=DISABLED)
        self.status_btn.pack(side=LEFT, padx=3)

        # Row 3: Calls, Remote, Monitor
        row3 = Frame(mode_frame, bg='#2A2A2A')
        row3.pack(pady=3)

        self.calls_btn = Button(row3,
                               text="📞 Calls",
                               font=('Arial', 10, 'bold'),
                               bg='#8BC34A',
                               fg='white',
                               command=lambda: self.switch_mode(0x07),
                               width=10,
                               height=1,
                               state=DISABLED)
        self.calls_btn.pack(side=LEFT, padx=3)

        self.remote_btn = Button(row3,
                                text="📱 Remote",
                                font=('Arial', 10, 'bold'),
                                bg='#E91E63',
                                fg='white',
                                command=lambda: self.switch_mode(0x08),
                                width=10,
                                height=1,
                                state=DISABLED)
        self.remote_btn.pack(side=LEFT, padx=3)

        self.monitor_btn = Button(row3,
                                 text="📊 Monitor",
                                 font=('Arial', 10, 'bold'),
                                 bg='#3F51B5',
                                 fg='white',
                                 command=lambda: self.switch_mode(0x09),
                                 width=10,
                                 height=1,
                                 state=DISABLED)
        self.monitor_btn.pack(side=LEFT, padx=3)

        # Row 4: Files (10th mode)
        row4 = Frame(mode_frame, bg='#2A2A2A')
        row4.pack(pady=3)

        self.files_btn = Button(row4,
                               text="📁 Files",
                               font=('Arial', 10, 'bold'),
                               bg='#673AB7',
                               fg='white',
                               command=lambda: self.switch_mode(0x0A),
                               width=10,
                               height=1,
                               state=DISABLED)
        self.files_btn.pack(side=LEFT, padx=3)

        # Devices list frame
        self.devices_frame = Frame(self.root, bg='#1E1E1E')
        self.devices_frame.pack(fill=BOTH, expand=True, padx=10)

        # Video display label
        self.video_label = Label(self.root, bg='black')
        self.video_label.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Bind mouse events for touch control (only works in Remote mode)
        self.video_label.bind("<ButtonPress-1>", self.on_mouse_press)
        self.video_label.bind("<B1-Motion>", self.on_mouse_drag)
        self.video_label.bind("<ButtonRelease-1>", self.on_mouse_release)

    def start_discovery(self):
        if self.running:
            return

        self.running = True
        self.status_label.config(text="🔍 Searching for phones...")
        self.search_btn.config(state=DISABLED)

        # Clear previous devices
        for widget in self.devices_frame.winfo_children():
            widget.destroy()

        threading.Thread(target=self.discover_devices, daemon=True).start()

    def discover_devices(self):
        discovered = {}

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('', self.broadcast_port))
            sock.settimeout(0.5)

            start_time = time.time()
            timeout = 10

            while self.running and (time.time() - start_time) < timeout:
                try:
                    data, addr = sock.recvfrom(1024)
                    message = data.decode()

                    if message.startswith("FAMILY_SCREEN_SHARE|"):
                        parts = message.split('|')
                        if len(parts) >= 3:
                            device_name = parts[1]
                            stream_port = int(parts[2])
                            device_ip = addr[0]

                            key = device_ip
                            if key not in discovered:
                                discovered[key] = (device_name, device_ip, stream_port)
                                self.add_device_button(device_name, device_ip, stream_port)

                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Discovery error: {e}")

            sock.close()

            if not discovered:
                self.status_label.config(text="❌ No phones found. Make sure phone app is running.")
            else:
                self.status_label.config(text=f"✅ Found {len(discovered)} device(s). Click to connect.")

        except Exception as e:
            self.status_label.config(text=f"❌ Error: {e}")
        finally:
            self.running = False
            self.search_btn.config(state=NORMAL)

    def add_device_button(self, name, ip, port):
        btn = Button(self.devices_frame,
                    text=f"📱 {name}\n{ip}",
                    font=('Arial', 14),
                    bg='#3498db',
                    fg='white',
                    command=lambda: self.connect_to_device(ip, port),
                    height=3,
                    width=40)
        btn.pack(pady=5)

    def connect_direct_ip(self):
        """Connect directly by IP address (for hotspot mode)"""
        from tkinter import simpledialog

        # Ask for IP address
        ip = simpledialog.askstring(
            "Direct IP Connection",
            "Enter phone's IP address:\n\n"
            "Common hotspot IPs:\n"
            "- Android: 192.168.43.1\n"
            "- iPhone: 172.20.10.1\n"
            "- Other: Check phone WiFi settings\n\n"
            "Enter IP:",
            initialvalue="192.168.43.1"
        )

        if ip:
            # Use default port
            port = 37021
            print(f"Attempting direct connection to {ip}:{port}...")
            self.status_label.config(text=f"🔗 Connecting to {ip}...")
            self.connect_to_device(ip, port)

    def connect_to_device(self, ip, port):
        if self.connected:
            return

        self.status_label.config(text=f"🔗 Connecting to {ip}...")
        threading.Thread(target=self._connect_thread, args=(ip, port), daemon=True).start()

    def _connect_thread(self, ip, port):
        try:
            self.stream_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.stream_socket.connect((ip, port))
            self.connected = True

            # Hide devices list, show video
            self.devices_frame.pack_forget()
            self.video_label.pack(fill=BOTH, expand=True, padx=10, pady=10)

            self.status_label.config(text="✅ Connected! Mode: SCREEN")
            self.disconnect_btn.config(state=NORMAL)
            self.search_btn.config(state=DISABLED)
            # Enable all 9 mode buttons
            self.screen_btn.config(state=NORMAL)
            self.camera_btn.config(state=NORMAL)
            self.gps_btn.config(state=NORMAL)
            self.sms_btn.config(state=NORMAL)
            self.photos_btn.config(state=NORMAL)
            self.status_btn.config(state=NORMAL)
            self.calls_btn.config(state=NORMAL)
            self.remote_btn.config(state=NORMAL)
            self.monitor_btn.config(state=NORMAL)
            self.files_btn.config(state=NORMAL)

            self.receive_stream()

        except Exception as e:
            self.status_label.config(text=f"❌ Connection failed: {e}")
            self.connected = False

    def receive_stream(self):
        try:
            while self.connected:
                # Read frame size (4 bytes)
                size_data = self.recv_exact(4)
                if not size_data:
                    break

                size = struct.unpack('>i', size_data)[0]  # signed int

                # Negative size means text data or binary file data
                if size < 0:
                    actual_size = -size

                    # Sanity check (50MB max)
                    if actual_size > 50 * 1024 * 1024:
                        print(f"Data too large: {actual_size} bytes")
                        break

                    # Receive the data
                    binary_data = self.recv_exact(actual_size)
                    if not binary_data:
                        break
                    # Heuristic: detect if payload is text (e.g., FILES|...)
                    text_like = False
                    try:
                        _prefix = binary_data[:32].decode('utf-8', errors='ignore')
                        if _prefix.startswith(('FILES|', 'GPS|', 'SMS|', 'PHOTOS|', 'STATUS|', 'CALL', 'MONITOR|')):
                            text_like = True
                    except Exception:
                        pass

                    # If chunked download is active, treat as chunk
                    if self.download_active and self._download_fh is not None:
                        try:
                            self._download_fh.write(binary_data)
                            self.download_received += len(binary_data)
                            if self.file_manager and hasattr(self.file_manager, 'set_status'):
                                pct = int(self.download_received * 100 / self.download_expected) if self.download_expected else 0
                                self.root.after(0, lambda p=pct: self.file_manager.set_status(f"Downloading… {p}%"))
                        except Exception as e:
                            print(f"Download write error: {e}")
                        continue

                    # Check if this is a file download
                    save_path = None
                    with self.download_lock:
                        if self.pending_download:
                            save_path = self.pending_download
                            self.pending_download = None  # Clear it

                    # If this block was actually text, restore pending download and handle as text
                    if save_path and text_like:
                        with self.download_lock:
                            self.pending_download = save_path
                        try:
                            data_str = binary_data.decode('utf-8')
                            self.display_text_data(data_str)
                        except Exception:
                            print(f"Received {len(binary_data)} bytes of binary data")
                        continue

                    if save_path:
                        # Save file download
                        try:
                            with open(save_path, 'wb') as f:
                                f.write(binary_data)
                            print(f"✅ File downloaded successfully!")
                            print(f"   Saved to: {save_path}")
                            print(f"   Size: {len(binary_data)} bytes ({len(binary_data)/1024:.1f} KB)")
                            messagebox.showinfo("Download Complete",
                                              f"File downloaded successfully!\n\nSaved to:\n{save_path}\n\nSize: {len(binary_data)/1024:.1f} KB")
                        except Exception as e:
                            print(f"❌ Failed to save file: {e}")
                            messagebox.showerror("Download Failed", f"Failed to save file:\n{e}")
                    else:
                        # Try to decode as text data (for other modes)
                        try:
                            data_str = binary_data.decode('utf-8')
                            self.display_text_data(data_str)
                        except Exception as e:
                            print(f"Text data decode error: {e}")
                            # If decode fails, it might be unexpected binary data
                            print(f"Received {len(binary_data)} bytes of binary data")

                    continue

                if size <= 0 or size > 10000000:  # 10MB limit
                    break

                # Read frame data
                compressed_data = self.recv_exact(size)
                if not compressed_data:
                    break

                # Decompress
                jpeg_data = zlib.decompress(compressed_data)

                # Decode JPEG
                nparr = np.frombuffer(jpeg_data, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

                if frame is not None:
                    self.display_frame(frame)

        except Exception as e:
            print(f"Stream error: {e}")
        finally:
            self.disconnect()

    def recv_exact(self, num_bytes):
        """Receive exactly num_bytes from socket"""
        if not self.stream_socket:
            return None
        data = b''
        while len(data) < num_bytes:
            try:
                chunk = self.stream_socket.recv(num_bytes - len(data))
                if not chunk:
                    return None
                data += chunk
            except Exception as e:
                print(f"Socket recv error: {e}")
                return None
        return data

    def display_frame(self, frame):
        """Display frame in GUI"""
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Store original frame dimensions for touch coordinate mapping
        orig_h, orig_w = frame_rgb.shape[:2]
        self.phone_width = orig_w
        self.phone_height = orig_h

        # Resize to fit window
        window_width = self.video_label.winfo_width()
        window_height = self.video_label.winfo_height()

        display_w, display_h = orig_w, orig_h
        if window_width > 1 and window_height > 1:
            h, w = frame_rgb.shape[:2]
            scale = min(window_width/w, window_height/h) * 0.95
            new_w = int(w * scale)
            new_h = int(h * scale)
            frame_rgb = cv2.resize(frame_rgb, (new_w, new_h))
            display_w, display_h = new_w, new_h

        # Store displayed frame size for coordinate mapping
        self.last_frame_size = (display_w, display_h)

        # Convert to ImageTk
        img = Image.fromarray(frame_rgb)
        imgtk = ImageTk.PhotoImage(image=img)

        self.video_label.imgtk = imgtk  # Keep reference
        self.video_label.configure(image=imgtk, text="")

    def map_coordinates(self, event_x, event_y):
        """Map display coordinates to phone coordinates"""
        if self.last_frame_size is None:
            return None, None

        # Get the video label dimensions
        label_width = self.video_label.winfo_width()
        label_height = self.video_label.winfo_height()

        # Get the displayed image dimensions
        display_w, display_h = self.last_frame_size

        # Calculate image position in label (centered)
        offset_x = (label_width - display_w) // 2
        offset_y = (label_height - display_h) // 2

        # Adjust coordinates to image space
        img_x = event_x - offset_x
        img_y = event_y - offset_y

        # Check if within image bounds
        if img_x < 0 or img_y < 0 or img_x >= display_w or img_y >= display_h:
            return None, None

        # Map to phone screen coordinates
        phone_x = int((img_x / display_w) * self.phone_width)
        phone_y = int((img_y / display_h) * self.phone_height)

        return phone_x, phone_y

    def on_mouse_press(self, event):
        """Handle mouse button press - start of tap or swipe"""
        # Only process in Remote mode (0x08)
        if self.current_mode != 0x08:
            return

        if not self.connected or not self.stream_socket:
            return

        # Record both display and phone coordinates for accurate swipe detection
        phone_x, phone_y = self.map_coordinates(event.x, event.y)
        if phone_x is not None:
            self.swipe_start_x = phone_x
            self.swipe_start_y = phone_y
            self.swipe_start_display_x = event.x
            self.swipe_start_display_y = event.y
            self.is_swiping = True

    def on_mouse_drag(self, event):
        """Handle mouse drag motion"""
        # Just track that we're dragging (actual swipe sent on release)
        if self.current_mode == 0x08 and self.is_swiping:
            pass  # We'll handle this on release

    def on_mouse_release(self, event):
        """Handle mouse button release - end of tap or swipe"""
        # Only process in Remote mode (0x08)
        if self.current_mode != 0x08:
            return

        if not self.connected or not self.stream_socket:
            return

        if not self.is_swiping:
            return

        # Get end position
        phone_x, phone_y = self.map_coordinates(event.x, event.y)
        if phone_x is None:
            self.is_swiping = False
            return

        # Calculate distance moved in DISPLAY coordinates for accurate detection
        display_distance = ((event.x - self.swipe_start_display_x) ** 2 +
                          (event.y - self.swipe_start_display_y) ** 2) ** 0.5

        # If moved very little on display, treat as tap; otherwise as swipe
        # 10 pixels on display = more sensitive, better for small movements
        if display_distance < 10:  # Less than 10 display pixels = tap
            self.send_touch_command(phone_x, phone_y)
            print(f"✓ Tap: Phone({phone_x},{phone_y})")
        else:  # Swipe
            self.send_swipe_command(self.swipe_start_x, self.swipe_start_y, phone_x, phone_y)
            print(f"⟿ Swipe: ({self.swipe_start_x},{self.swipe_start_y}) -> ({phone_x},{phone_y}) [Distance: {display_distance:.1f}px]")

        # Reset swipe tracking
        self.is_swiping = False
        self.swipe_start_x = None
        self.swipe_start_y = None
        self.swipe_start_display_x = None
        self.swipe_start_display_y = None

    def send_touch_command(self, x, y):
        """Send touch coordinates to phone"""
        try:
            if not self.stream_socket:
                return

            # Send touch command: CMD_TOUCH (0x0C) + x (4 bytes) + y (4 bytes)
            import struct
            command = bytes([0x0C])  # CMD_TOUCH
            command += struct.pack('>i', x)  # x coordinate (big-endian int)
            command += struct.pack('>i', y)  # y coordinate (big-endian int)

            self.stream_socket.send(command)
            print(f"Sent touch command: ({x}, {y})")
        except Exception as e:
            print(f"Failed to send touch command: {e}")

    def send_swipe_command(self, x1, y1, x2, y2):
        """Send swipe coordinates to phone"""
        try:
            if not self.stream_socket:
                return

            # Send swipe command: CMD_SWIPE (0x0D) + x1 + y1 + x2 + y2 (4 bytes each)
            import struct
            command = bytes([0x0D])  # CMD_SWIPE
            command += struct.pack('>i', x1)  # start x (big-endian int)
            command += struct.pack('>i', y1)  # start y (big-endian int)
            command += struct.pack('>i', x2)  # end x (big-endian int)
            command += struct.pack('>i', y2)  # end y (big-endian int)

            self.stream_socket.send(command)
            print(f"Sent swipe command: ({x1},{y1}) -> ({x2},{y2})")
        except Exception as e:
            print(f"Failed to send swipe command: {e}")

    def display_gps_data(self, gps_string):
        """Display GPS data in GUI"""
        parts = gps_string.split('|')

        if len(parts) >= 2 and parts[1] == "NO_LOCATION":
            text = "📍 GPS Mode\n\n⏳ Waiting for GPS fix...\n\nMake sure location is enabled on your phone"
            self.video_label.configure(text=text, image="",
                                      font=('Arial', 18, 'bold'),
                                      fg='yellow', bg='#1E1E1E')
        elif len(parts) >= 7:
            try:
                latitude = float(parts[1])
                longitude = float(parts[2])
                accuracy = float(parts[3])
                speed = float(parts[4])
                altitude = float(parts[5])
                timestamp = int(parts[6])

                # Format time
                from datetime import datetime
                dt = datetime.fromtimestamp(timestamp / 1000)
                time_str = dt.strftime('%H:%M:%S')

                # Create display text
                text = f"📍 GPS LOCATION\n\n"
                text += f"Latitude:  {latitude:.6f}°\n"
                text += f"Longitude: {longitude:.6f}°\n\n"
                text += f"Accuracy:  {accuracy:.1f} meters\n"
                text += f"Altitude:  {altitude:.1f} meters\n"
                text += f"Speed:     {speed * 3.6:.1f} km/h\n\n"
                text += f"Last update: {time_str}\n\n"
                text += f"🌍 View on map:\n"
                text += f"https://www.google.com/maps?q={latitude},{longitude}"

                self.video_label.configure(text=text, image="",
                                          font=('Courier', 14, 'bold'),
                                          fg='#00FF00', bg='#1E1E1E',
                                          justify=LEFT)

                print(f"GPS: {latitude:.6f}, {longitude:.6f} (±{accuracy:.1f}m)")

            except Exception as e:
                print(f"GPS parse error: {e}")
        else:
            self.video_label.configure(text="📍 GPS Mode\n\nInvalid GPS data",
                                      image="", font=('Arial', 18),
                                      fg='red', bg='#1E1E1E')

    def display_text_data(self, data_str):
        """Route text data to appropriate display method"""
        try:
            if data_str.startswith("GPS|"):
                self.display_gps_data(data_str)
            elif data_str.startswith("SMS|"):
                self.display_sms_data(data_str)
            elif data_str.startswith("PHOTOS|"):
                self.display_photos_data(data_str)
            elif data_str.startswith("STATUS|"):
                self.display_status_data(data_str)
            elif data_str.startswith("CALL|"):
                self.display_call_data(data_str)
            elif data_str.startswith("MONITOR|"):
                self.display_monitor_data(data_str)
            elif data_str.startswith("FILES|"):
                self.display_files_data(data_str)
            else:
                self.video_label.configure(text=f"📱 Data Received:\n\n{data_str[:500]}",
                                          image="", font=('Courier', 12),
                                          fg='white', bg='#1E1E1E')
        except Exception as e:
            print(f"Display text data error: {e}")

    def display_sms_data(self, data_str):
        """Display SMS messages and save to file"""
        parts = data_str.split('|', 2)
        if len(parts) < 2:
            return

        if parts[1] == "NO_PERMISSION":
            text = "💬 SMS MODE\n\n⚠️ Permission Required\n\nGrant SMS permission on phone"
            self.video_label.configure(text=text, image="",
                                      font=('Arial', 16, 'bold'),
                                      fg='yellow', bg='#1E1E1E')
        elif parts[1] == "DATA" and len(parts) >= 3:
            try:
                import json
                from datetime import datetime
                sms_list = json.loads(parts[2])

                # Save ALL SMS to text file on laptop
                import os
                timestamp_now = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"sms_log_{timestamp_now}.txt"
                full_path = os.path.abspath(filename)

                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("=" * 70 + "\n")
                    f.write("           SMS MESSAGES - COMPLETE LOG\n")
                    f.write("=" * 70 + "\n\n")
                    f.write(f"Total Messages: {len(sms_list)}\n")
                    f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    f.write("=" * 70 + "\n\n")

                    for i, sms in enumerate(sms_list, 1):
                        msg_type = sms.get('type', 1)
                        if msg_type == 1:
                            icon_label = "RECEIVED FROM"
                        elif msg_type == 2:
                            icon_label = "SENT TO"
                        else:
                            icon_label = "MESSAGE"

                        # Format timestamp
                        try:
                            timestamp = sms.get('date', 0)
                            dt = datetime.fromtimestamp(timestamp / 1000)
                            date_str = dt.strftime('%Y-%m-%d %H:%M:%S')
                        except:
                            date_str = "Unknown date"

                        f.write(f"MESSAGE #{i}\n")
                        f.write(f"{icon_label}: {sms['from']}\n")
                        f.write(f"Date: {date_str}\n")
                        f.write(f"Message:\n{sms['body']}\n")
                        f.write("\n" + "=" * 70 + "\n\n")

                print(f"✅ SMS saved to {full_path}")

                # Display summary on screen
                text = f"💬 SMS MESSAGES ({len(sms_list)} messages)\n\n"
                text += f"✅ Saved to:\n{full_path}\n\n"
                text += "Recent Messages (First 10):\n\n"

                for i, sms in enumerate(sms_list[:10]):  # Show first 10
                    msg_type = sms.get('type', 1)
                    icon = "📨" if msg_type == 1 else "📤"

                    try:
                        timestamp = sms.get('date', 0)
                        dt = datetime.fromtimestamp(timestamp / 1000)
                        date_str = dt.strftime('%m/%d %H:%M')
                    except:
                        date_str = ""

                    text += f"{icon} {sms['from']} | {date_str}\n"
                    # Truncate for display
                    body = sms['body'][:50] + "..." if len(sms['body']) > 50 else sms['body']
                    text += f"   {body}\n\n"

                self.video_label.configure(text=text, image="",
                                          font=('Courier', 10),
                                          fg='#00FFFF', bg='#1E1E1E',
                                          justify=LEFT)
            except Exception as e:
                print(f"SMS parse error: {e}")

    def display_photos_data(self, data_str):
        """Display photos list"""
        parts = data_str.split('|', 2)
        if len(parts) < 2:
            return

        if parts[1] == "NO_PERMISSION":
            text = "📸 PHOTOS MODE\n\n⚠️ Permission Required\n\nGrant storage permission on phone"
            self.video_label.configure(text=text, image="",
                                      font=('Arial', 16, 'bold'),
                                      fg='yellow', bg='#1E1E1E')
        elif parts[1] == "DATA" and len(parts) >= 3:
            try:
                import json
                photos_list = json.loads(parts[2])
                total_size = sum(p['size'] for p in photos_list) / 1024 / 1024  # MB
                text = f"📸 PHOTO GALLERY\n\n"
                text += f"Total Photos: {len(photos_list)}\n"
                text += f"Total Size: {total_size:.1f} MB\n\n"
                text += "Recent Photos:\n"
                for i, photo in enumerate(photos_list[:20]):  # Show first 20
                    size_mb = photo['size'] / 1024 / 1024
                    text += f"{i+1}. {photo['name']} ({size_mb:.1f} MB)\n"

                self.video_label.configure(text=text, image="",
                                          font=('Courier', 11),
                                          fg='#FF9800', bg='#1E1E1E',
                                          justify=LEFT)
            except Exception as e:
                print(f"Photos parse error: {e}")

    def display_status_data(self, data_str):
        """Display phone status"""
        parts = data_str.split('|', 2)
        if len(parts) < 3:
            return

        try:
            import json
            status = json.loads(parts[2])

            text = "🔋 PHONE STATUS\n\n"
            text += "BATTERY:\n"
            text += f"  Level: {status.get('battery_level', 0)}%"
            if status.get('battery_charging'):
                text += " ⚡ (Charging)"
            text += f"\n  Temperature: {status.get('battery_temp', 0):.1f}°C\n\n"

            text += "STORAGE:\n"
            text += f"  Total: {status.get('storage_total_gb', 0):.1f} GB\n"
            text += f"  Used: {status.get('storage_used_gb', 0):.1f} GB\n"
            text += f"  Free: {status.get('storage_free_gb', 0):.1f} GB\n\n"

            text += "RAM:\n"
            text += f"  Total: {status.get('ram_total_gb', 0):.1f} GB\n"
            text += f"  Used: {status.get('ram_used_gb', 0):.1f} GB\n"
            text += f"  Available: {status.get('ram_available_gb', 0):.1f} GB"

            self.video_label.configure(text=text, image="",
                                      font=('Courier', 14, 'bold'),
                                      fg='#4CAF50', bg='#1E1E1E',
                                      justify=LEFT)
        except Exception as e:
            print(f"Status parse error: {e}")

    def display_call_data(self, data_str):
        """Display complete call history and save to file"""
        parts = data_str.split('|', 2)
        if len(parts) < 2:
            return

        if parts[1] == "NO_PERMISSION":
            text = "📞 CALL HISTORY\n\n⚠️ Permission Required\n\nGrant call log permission on phone"
            self.video_label.configure(text=text, image="",
                                      font=('Arial', 16, 'bold'),
                                      fg='yellow', bg='#1E1E1E')
        elif parts[1] == "DATA" and len(parts) >= 3:
            try:
                import json
                from datetime import datetime
                calls_list = json.loads(parts[2])

                # Save ALL calls to text file on laptop
                import os
                timestamp_now = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"call_log_{timestamp_now}.txt"
                full_path = os.path.abspath(filename)

                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("=" * 70 + "\n")
                    f.write("           CALL HISTORY - COMPLETE LOG\n")
                    f.write("=" * 70 + "\n\n")
                    f.write(f"Total Calls: {len(calls_list)}\n")
                    f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    f.write("=" * 70 + "\n\n")

                    for i, call in enumerate(calls_list, 1):
                        # Call type
                        call_type = call.get('type', 0)
                        if call_type == 1:
                            type_label = "INCOMING"
                        elif call_type == 2:
                            type_label = "OUTGOING"
                        elif call_type == 3:
                            type_label = "MISSED"
                        else:
                            type_label = "UNKNOWN"

                        # Number and name
                        number = call.get('number', 'Unknown')
                        name = call.get('name', '')

                        # Duration
                        duration = call.get('duration', 0)
                        if duration > 0:
                            mins = duration // 60
                            secs = duration % 60
                            duration_str = f"{mins}m {secs}s" if mins > 0 else f"{secs}s"
                        else:
                            duration_str = "Not answered"

                        # Date/time
                        try:
                            timestamp = call.get('date', 0)
                            dt = datetime.fromtimestamp(timestamp / 1000)
                            date_str = dt.strftime('%Y-%m-%d %H:%M:%S')
                        except:
                            date_str = "Unknown date"

                        f.write(f"CALL #{i}\n")
                        f.write(f"Type: {type_label}\n")
                        f.write(f"Contact: {name if name else number}\n")
                        f.write(f"Number: {number}\n")
                        f.write(f"Duration: {duration_str}\n")
                        f.write(f"Date: {date_str}\n")
                        f.write("\n" + "=" * 70 + "\n\n")

                print(f"✅ Call log saved to {full_path}")

                # Display summary on screen
                text = f"📞 CALL HISTORY ({len(calls_list)} calls)\n\n"
                text += f"✅ Saved to:\n{full_path}\n\n"
                text += "Recent Calls (First 10):\n\n"

                for i, call in enumerate(calls_list[:10]):  # Show first 10
                    # Call type icons
                    call_type = call.get('type', 0)
                    if call_type == 1:
                        icon = "📞"
                    elif call_type == 2:
                        icon = "📤"
                    elif call_type == 3:
                        icon = "❌"
                    else:
                        icon = "📱"

                    # Format
                    number = call.get('number', 'Unknown')
                    name = call.get('name', '')
                    contact = name if name else number

                    duration = call.get('duration', 0)
                    duration_str = f"{duration//60}m{duration%60}s" if duration > 0 else "N/A"

                    try:
                        timestamp = call.get('date', 0)
                        dt = datetime.fromtimestamp(timestamp / 1000)
                        date_str = dt.strftime('%m/%d %H:%M')
                    except:
                        date_str = "?"

                    text += f"{icon} {contact} | {date_str} | {duration_str}\n"

                self.video_label.configure(text=text, image="",
                                          font=('Courier', 10),
                                          fg='#8BC34A', bg='#1E1E1E',
                                          justify=LEFT)
            except Exception as e:
                print(f"Call history parse error: {e}")

    def display_monitor_data(self, data_str):
        """Display system monitor with phone details"""
        parts = data_str.split('|', 2)
        if len(parts) < 3:
            return

        try:
            import json
            monitor = json.loads(parts[2])

            text = "📊 SYSTEM MONITOR & PHONE DETAILS\n\n"

            # Phone Information
            text += "📱 PHONE INFORMATION:\n"
            text += f"  Model: {monitor.get('phone_manufacturer', 'N/A')} {monitor.get('phone_model', 'N/A')}\n"
            text += f"  Brand: {monitor.get('phone_brand', 'N/A')}\n"
            text += f"  Device: {monitor.get('device_name', 'N/A')}\n"
            text += f"  Android: {monitor.get('android_version', 'N/A')} (SDK {monitor.get('android_sdk', 'N/A')})\n"
            text += f"  IMEI: {monitor.get('imei', 'N/A')}\n"

            # Network operator
            network_op = monitor.get('network_operator', '')
            sim_op = monitor.get('sim_operator', '')
            if network_op or sim_op:
                text += f"  Carrier: {network_op or sim_op}\n"
            text += "\n"

            # Network stats
            text += "🌐 NETWORK:\n"
            text += f"  Downloaded: {monitor.get('network_rx_mb', 0):.1f} MB\n"
            text += f"  Uploaded: {monitor.get('network_tx_mb', 0):.1f} MB\n\n"

            # Memory
            text += "💾 MEMORY:\n"
            text += f"  Available: {monitor.get('ram_available_mb', 0):.0f} MB\n"
            if monitor.get('ram_low_memory'):
                text += "  ⚠️ LOW MEMORY WARNING\n\n"
            else:
                text += "  ✅ Memory OK\n\n"

            # Processes
            text += "⚙️ PROCESSES:\n"
            text += f"  Running: {monitor.get('running_processes', 0)} apps\n"

            self.video_label.configure(text=text, image="",
                                      font=('Courier', 11),
                                      fg='#3F51B5', bg='#1E1E1E',
                                      justify=LEFT)
        except Exception as e:
            print(f"Monitor parse error: {e}")

    def display_files_data(self, data_str):
        """Display file browser in separate window"""
        parts = data_str.split('|', 2)
        if len(parts) < 2:
            return

        # Create file manager window if not exists
        if self.file_manager is None:
            self.file_manager = FileManagerWindow(self.root, self)

        if parts[1] == "NO_PERMISSION":
            messagebox.showwarning("Permission Required",
                                  "Grant storage permission on phone to use file manager")
            self.file_manager.hide()
        elif parts[1] == "DOWNLOAD":
            try:
                # Expected formats:
                # FILES|DOWNLOAD|START|<size>|<name>
                # FILES|DOWNLOAD|END
                sub = parts[2] if len(parts) >= 3 else ""
                tokens = sub.split('|') if sub else []
                if tokens and tokens[0] == 'START' and len(tokens) >= 3:
                    total_size = int(tokens[1])
                    file_name = tokens[2]
                    save_path = None
                    with self.download_lock:
                        save_path = self.pending_download
                        # do not clear pending yet; will clear on completion
                    if not save_path:
                        # Ask user where to save if not already selected
                        save_path = filedialog.asksaveasfilename(title='Save file as', initialfile=file_name)
                        with self.download_lock:
                            self.pending_download = save_path
                    if save_path:
                        try:
                            # Open file for writing
                            self._download_fh = open(save_path, 'wb')
                            self.download_active = True
                            self.download_expected = total_size
                            self.download_received = 0
                            self.download_save_path = save_path
                            if self.file_manager and hasattr(self.file_manager, 'set_status'):
                                self.file_manager.set_status(f"Downloading… 0%")
                        except Exception as e:
                            messagebox.showerror('Download', f'Cannot open file to save:\n{e}')
                elif tokens and tokens[0] == 'END':
                    # Finalize download
                    try:
                        if self._download_fh:
                            self._download_fh.close()
                    except Exception:
                        pass
                    finally:
                        self._download_fh = None
                        self.download_active = False
                        with self.download_lock:
                            self.pending_download = None
                    if self.download_save_path:
                        messagebox.showinfo('Download Complete', f"Saved to:\n{self.download_save_path}")
                        self.download_save_path = None
                    if self.file_manager and hasattr(self.file_manager, 'set_status'):
                        self.file_manager.set_status('Ready')
            except Exception as e:
                print(f"Files download ctrl error: {e}")

        elif parts[1] == "DATA" and len(parts) >= 3:
            try:
                data = json.loads(parts[2])
                # Show and update file manager window
                self.file_manager.show()
                self.file_manager.update_listing(data)
            except Exception as e:
                print(f"Files parse error: {e}")
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Failed to parse file data: {e}")
        elif parts[1] == "ERROR":
            error_msg = parts[2] if len(parts) > 2 else "Unknown error"
            messagebox.showerror("File Browser Error", error_msg)
        elif parts[1] == "SUCCESS":
            # Operation successful (delete, rename, create)
            success_msg = parts[2] if len(parts) > 2 else "Operation successful"
            print(f"✅ {success_msg}")
            # Refresh file listing
            if self.file_manager:
                self.file_manager.refresh()

    def request_file_listing(self, path):
        """Request directory listing from phone"""
        try:
            if not self.stream_socket or not self.connected:
                return

            # Send file list request: CMD_FILE_LIST (0x0E) + path length + path
            cmd = bytes([0x0E])  # CMD_FILE_LIST
            path_bytes = path.encode('utf-8')
            cmd += struct.pack('>i', len(path_bytes))
            cmd += path_bytes

            self.stream_socket.send(cmd)
            print(f"Requested file listing for: {path}")
        except Exception as e:
            print(f"Failed to request file listing: {e}")
            messagebox.showerror("Error", f"Failed to request file listing: {e}")

    def download_file_from_phone(self, phone_path, save_path):
        """Download file from phone to laptop"""
        try:
            if not self.stream_socket or not self.connected:
                return

            # Store save path for when file data arrives
            with self.download_lock:
                self.pending_download = save_path

            # Send download request: CMD_FILE_DOWNLOAD (0x0F) + path length + path
            cmd = bytes([0x0F])  # CMD_FILE_DOWNLOAD
            path_bytes = phone_path.encode('utf-8')
            cmd += struct.pack('>i', len(path_bytes))
            cmd += path_bytes

            self.stream_socket.send(cmd)
            print(f"📥 Requesting download: {phone_path}")
            print(f"   Will save to: {save_path}")

        except Exception as e:
            print(f"Failed to download file: {e}")
            messagebox.showerror("Error", f"Failed to download file: {e}")
            with self.download_lock:
                self.pending_download = None

    def upload_file_to_phone(self, local_path, phone_path):
        """Upload file from laptop to phone"""
        try:
            if not self.stream_socket or not self.connected:
                return

            # Read file
            with open(local_path, 'rb') as f:
                file_data = f.read()

            # Send upload command: CMD_FILE_UPLOAD (0x10) + phone path + file data
            cmd = bytes([0x10])  # CMD_FILE_UPLOAD

            # Phone path
            phone_path_bytes = phone_path.encode('utf-8')
            cmd += struct.pack('>i', len(phone_path_bytes))
            cmd += phone_path_bytes

            # File size
            cmd += struct.pack('>i', len(file_data))

            # Send command + data
            self.stream_socket.send(cmd + file_data)
            print(f"Uploading file: {local_path} -> {phone_path} ({len(file_data)} bytes)")

            messagebox.showinfo("Upload", f"Uploading {os.path.basename(local_path)}...")

            # Refresh after upload (wait a bit)
            self.root.after(1000, lambda: self.file_manager.refresh() if self.file_manager else None)

        except Exception as e:
            print(f"Failed to upload file: {e}")
            messagebox.showerror("Error", f"Failed to upload file: {e}")

    def delete_file_on_phone(self, phone_path):
        """Delete file/folder on phone"""
        try:
            if not self.stream_socket or not self.connected:
                return

            # Send delete command: CMD_FILE_DELETE (0x11) + path length + path
            cmd = bytes([0x11])  # CMD_FILE_DELETE
            path_bytes = phone_path.encode('utf-8')
            cmd += struct.pack('>i', len(path_bytes))
            cmd += path_bytes

            self.stream_socket.send(cmd)
            print(f"Deleting: {phone_path}")

            # Refresh after deletion (wait a bit)
            self.root.after(500, lambda: self.file_manager.refresh() if self.file_manager else None)

        except Exception as e:
            print(f"Failed to delete file: {e}")
            messagebox.showerror("Error", f"Failed to delete file: {e}")

    def rename_file_on_phone(self, old_path, new_path):
        """Rename file/folder on phone"""
        try:
            if not self.stream_socket or not self.connected:
                return

            # Send rename command: CMD_FILE_RENAME (0x12) + old path + new path
            cmd = bytes([0x12])  # CMD_FILE_RENAME

            old_path_bytes = old_path.encode('utf-8')
            cmd += struct.pack('>i', len(old_path_bytes))
            cmd += old_path_bytes

            new_path_bytes = new_path.encode('utf-8')
            cmd += struct.pack('>i', len(new_path_bytes))
            cmd += new_path_bytes

            self.stream_socket.send(cmd)
            print(f"Renaming: {old_path} -> {new_path}")

            # Refresh after rename (wait a bit)
            self.root.after(500, lambda: self.file_manager.refresh() if self.file_manager else None)

        except Exception as e:
            print(f"Failed to rename file: {e}")
            messagebox.showerror("Error", f"Failed to rename file: {e}")

    def create_folder_on_phone(self, parent_path, folder_name):
        """Create new folder on phone"""
        try:
            if not self.stream_socket or not self.connected:
                return

            # Send mkdir command: CMD_FILE_MKDIR (0x13) + parent path + folder name
            cmd = bytes([0x13])  # CMD_FILE_MKDIR

            parent_path_bytes = parent_path.encode('utf-8')
            cmd += struct.pack('>i', len(parent_path_bytes))
            cmd += parent_path_bytes

            folder_name_bytes = folder_name.encode('utf-8')
            cmd += struct.pack('>i', len(folder_name_bytes))
            cmd += folder_name_bytes

            self.stream_socket.send(cmd)
            print(f"Creating folder: {parent_path}/{folder_name}")

            # Refresh after creation (wait a bit)
            self.root.after(500, lambda: self.file_manager.refresh() if self.file_manager else None)

        except Exception as e:
            print(f"Failed to create folder: {e}")
            messagebox.showerror("Error", f"Failed to create folder: {e}")

    def disconnect(self):
        self.connected = False

        if self.stream_socket:
            try:
                self.stream_socket.close()
            except:
                pass
            self.stream_socket = None

        # Show devices list again
        self.video_label.pack_forget()
        self.devices_frame.pack(fill=BOTH, expand=True, padx=10)

        self.status_label.config(text="⏹️ Disconnected")
        self.disconnect_btn.config(state=DISABLED)
        self.search_btn.config(state=NORMAL)
        # Disable all 9 mode buttons
        self.screen_btn.config(state=DISABLED)
        self.camera_btn.config(state=DISABLED)
        self.gps_btn.config(state=DISABLED)
        self.sms_btn.config(state=DISABLED)
        self.photos_btn.config(state=DISABLED)
        self.status_btn.config(state=DISABLED)
        self.calls_btn.config(state=DISABLED)
        self.remote_btn.config(state=DISABLED)
        self.monitor_btn.config(state=DISABLED)
        self.files_btn.config(state=DISABLED)

        # Clear video
        self.video_label.configure(image='', text='')

    def switch_mode(self, mode):
        """Switch between all 9 modes"""
        if not self.connected or not self.stream_socket:
            return

        try:
            # Send mode command to phone
            self.stream_socket.send(bytes([mode]))

            # Track current mode for touch control
            self.current_mode = mode

            # Change cursor for Remote mode
            if mode == 0x08:  # Remote mode
                self.video_label.config(cursor="hand2")  # Hand cursor for touch control
            else:
                self.video_label.config(cursor="")  # Normal cursor

            mode_names = {
                0x01: "SCREEN 📺",
                0x02: "CAMERA 📹",
                0x03: "GPS 📍",
                0x04: "SMS 💬",
                0x05: "PHOTOS 📸",
                0x06: "STATUS 🔋",
                0x07: "CALLS 📞",
                0x08: "REMOTE 📱 (Touch Enabled - Click & Drag!)",
                0x09: "MONITOR 📊",
                0x0A: "FILES 📁 (Full Filesystem Browser)"
            }

            mode_name = mode_names.get(mode, "UNKNOWN")
            self.status_label.config(text=f"✅ Connected! Mode: {mode_name}")
            print(f"Switched to {mode_name} mode")
        except Exception as e:
            print(f"Mode switch error: {e}")

    def run(self):
        """Start the GUI"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def on_closing(self):
        """Cleanup before closing"""
        self.running = False
        self.disconnect()
        self.root.destroy()


if __name__ == "__main__":
    print("  Family Screen Share - Laptop Receiver")
    print(" Start the app on your phone first!")
    print("=" * 50)

    receiver = PhoneScreenReceiver()
    receiver.run()
