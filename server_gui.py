import customtkinter as ctk
import subprocess
import threading
import sys
import os

class ServerControlPanel(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Server Control Panel")
        self.geometry("800x600")
        ctk.set_appearance_mode("dark")

        self.server_process = None
        self.log_thread = None

        # --- UI Widget Setup ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Control Frame for buttons
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        self.start_button = ctk.CTkButton(self.control_frame, text="Start Server", command=self.start_server)
        self.start_button.pack(side="left", padx=10)

        self.stop_button = ctk.CTkButton(self.control_frame, text="Stop Server", command=self.stop_server, state="disabled")
        self.stop_button.pack(side="left", padx=10)

        # Console Textbox
        self.console = ctk.CTkTextbox(self, font=("Courier New", 12))
        self.console.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self.console.configure(state="disabled")

        # Ensure server stops when window is closed
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def update_console(self, text):
        """Inserts text into the console in a thread-safe way."""
        self.console.configure(state="normal")
        self.console.insert("end", text)
        self.console.see("end") # Auto-scroll to the bottom
        self.console.configure(state="disabled")

    def log_reader(self, pipe):
        """Reads output from the server process line-by-line."""
        try:
            for line in iter(pipe.readline, ''):
                # Schedule the UI update on the main thread
                self.after(0, self.update_console, line)
        finally:
            pipe.close()

    def start_server(self):
        """Starts the app.py script as a subprocess."""
        self.log_message("--- Starting server... ---\n")
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        
        # Command to run the app.py script using the same Python executable
        # This ensures it runs within the same venv
        command = [sys.executable, "-u", "app.py"]
        
        self.server_process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1, # Line-buffered
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )
        
        # Start a thread to read the server's output
        self.log_thread = threading.Thread(target=self.log_reader, args=(self.server_process.stdout,))
        self.log_thread.daemon = True
        self.log_thread.start()

    def stop_server(self):
        """Stops the server subprocess."""
        if self.server_process:
            self.log_message("\n--- Stopping server... ---\n")
            self.server_process.terminate() # Terminate the process
            self.server_process = None
        
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def log_message(self, message):
        """Utility to log messages from the GUI itself."""
        self.update_console(message)
    
    def on_closing(self):
        """Handles the window close event."""
        self.stop_server()
        self.destroy()

if __name__ == "__main__":
    app = ServerControlPanel()
    app.mainloop()