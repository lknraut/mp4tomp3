import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from moviepy.editor import VideoFileClip

class VideoToMp3Converter:
    def __init__(self, root):
        self.root = root
        self.root.title("Video to MP3 Converter")
        self.root.geometry("600x450")
        self.root.resizable(False, False)

        # Variables
        self.source_folder = tk.StringVar()
        self.dest_folder = tk.StringVar()
        self.is_converting = False
        self.files_to_convert = []

        # --- UI Layout ---
        
        # Title
        title_label = tk.Label(root, text="Batch Video to MP3 Converter", font=("Arial", 16, "bold"), pady=10)
        title_label.pack()

        # Input Folder Section
        input_frame = tk.LabelFrame(root, text="Source", padx=10, pady=10)
        input_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(input_frame, text="Video Folder:").grid(row=0, column=0, sticky="w")
        tk.Entry(input_frame, textvariable=self.source_folder, width=50).grid(row=0, column=1, padx=5)
        tk.Button(input_frame, text="Browse", command=self.select_source_folder).grid(row=0, column=2)

        # Output Folder Section
        output_frame = tk.LabelFrame(root, text="Destination", padx=10, pady=10)
        output_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(output_frame, text="Save MP3s to:").grid(row=0, column=0, sticky="w")
        tk.Entry(output_frame, textvariable=self.dest_folder, width=50).grid(row=0, column=1, padx=5)
        tk.Button(output_frame, text="Browse", command=self.select_dest_folder).grid(row=0, column=2)

        # Options Section
        options_frame = tk.Frame(root, pady=10)
        options_frame.pack()
        
        self.mode_var = tk.StringVar(value="bulk")
        tk.Radiobutton(options_frame, text="Convert All in Folder (Bulk)", variable=self.mode_var, value="bulk").pack(side="left", padx=10)
        tk.Radiobutton(options_frame, text="Select Specific File (One by One)", variable=self.mode_var, value="single").pack(side="left", padx=10)

        # Action Button
        self.convert_btn = tk.Button(root, text="START CONVERSION", bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), command=self.start_conversion_thread)
        self.convert_btn.pack(pady=10, ipadx=20, ipady=5)

        # Progress Section
        self.progress_label = tk.Label(root, text="Ready", fg="gray")
        self.progress_label.pack()
        
        self.progress_bar = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate")
        self.progress_bar.pack(pady=5)

        # Log/Status Area
        self.log_text = tk.Text(root, height=8, width=70, state="disabled", font=("Consolas", 9))
        self.log_text.pack(pady=10)

    # --- Functions ---

    def select_source_folder(self):
        if self.mode_var.get() == "bulk":
            folder = filedialog.askdirectory()
            if folder:
                self.source_folder.set(folder)
        else:
            file = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv *.flv")])
            if file:
                self.source_folder.set(file)

    def select_dest_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.dest_folder.set(folder)

    def log_message(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")

    def start_conversion_thread(self):
        if self.is_converting:
            return
        
        # Validation
        source = self.source_folder.get()
        dest = self.dest_folder.get()

        if not source or not dest:
            messagebox.showerror("Error", "Please select both source and destination folders.")
            return

        # Start processing in a separate thread to keep UI responsive
        self.is_converting = True
        self.convert_btn.config(state="disabled", text="Converting...")
        threading.Thread(target=self.process_conversion, args=(source, dest), daemon=True).start()

    def process_conversion(self, source, dest):
        try:
            files_to_process = []

            # Determine files based on mode
            if self.mode_var.get() == "bulk":
                if not os.path.isdir(source):
                    messagebox.showerror("Error", "Source must be a folder for Bulk mode.")
                    return
                
                valid_extensions = ('.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv')
                all_files = os.listdir(source)
                files_to_process = [os.path.join(source, f) for f in all_files if f.lower().endswith(valid_extensions)]
            else:
                # Single file mode
                if not os.path.isfile(source):
                    messagebox.showerror("Error", "Source must be a file for Single mode.")
                    return
                files_to_process = [source]

            total_files = len(files_to_process)
            if total_files == 0:
                self.log_message("No video files found in the source folder.")
                self.reset_ui()
                return

            self.log_message(f"Found {total_files} file(s) to convert.")
            self.progress_bar["maximum"] = total_files
            self.progress_bar["value"] = 0

            # Conversion Loop
            for index, video_path in enumerate(files_to_process):
                filename = os.path.basename(video_path)
                name_without_ext = os.path.splitext(filename)[0]
                mp3_path = os.path.join(dest, f"{name_without_ext}.mp3")

                self.progress_label.config(text=f"Converting: {filename}...")
                self.log_message(f"Processing: {filename}")

                try:
                    # Load video and extract audio
                    video_clip = VideoFileClip(video_path)
                    
                    if video_clip.audio is None:
                        self.log_message(f"Skipped (No Audio): {filename}")
                    else:
                        # Write audio to file
                        # logger=None suppresses the moviepy console output
                        video_clip.audio.write_audiofile(mp3_path, codec='mp3', logger=None)
                        video_clip.close()
                        self.log_message(f"Saved: {name_without_ext}.mp3")
                    
                except Exception as e:
                    self.log_message(f"Failed: {filename} - {str(e)}")

                # Update progress bar
                self.progress_bar["value"] = index + 1
                self.root.update_idletasks()

            messagebox.showinfo("Success", "Conversion process completed!")
            self.log_message("--- All Tasks Finished ---")

        except Exception as e:
            messagebox.showerror("Critical Error", str(e))
        
        finally:
            self.reset_ui()

    def reset_ui(self):
        self.is_converting = False
        self.convert_btn.config(state="normal", text="START CONVERSION")
        self.progress_label.config(text="Ready")
        self.progress_bar["value"] = 0

# --- Main Execution ---
if __name__ == "__main__":
    root = tk.Tk()
    app = VideoToMp3Converter(root)
    root.mainloop()
