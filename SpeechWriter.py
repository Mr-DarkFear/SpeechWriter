import speech_recognition as sr
import keyboard
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading

class SpeechWriterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("SpeechWriter")
        self.root.geometry("500x400")
        self.root.resizable(True, True)
        
        # Variables
        self.is_loop_listening = False
        self.smart_listening = tk.BooleanVar(value=False)
        self.end_of_line = tk.StringVar(value="")
        
        # Speech Recognition
        self.r = sr.Recognizer()
        self.mic = sr.Microphone()
        
        self.setup_gui()
        
    def setup_gui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="SpeechWriter", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))

        title_label = ttk.Label(main_frame, text="by: Mr-DarkFear (Lê Nguyễn Gia Bảo)\n(được tạo bởi: Mr_DarkFear (Lê Nguyễn Gia Bảo))", 
                               font=("Consolas", 10, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Settings frame
        settings_frame = ttk.LabelFrame(main_frame, text="Cài đặt", padding="15")
        settings_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Smart listening checkbox
        smart_check = ttk.Checkbutton(settings_frame, 
                                     text="Smart Listening khi dùng chế độ lặp",
                                     variable=self.smart_listening)
        smart_check.pack(anchor=tk.W, pady=(0, 10))
        
        # End of line input
        line_frame = ttk.Frame(settings_frame)
        line_frame.pack(fill=tk.X)
        
        ttk.Label(line_frame, text="Kết thúc dòng (Normal mode):").pack(side=tk.LEFT)
        line_entry = ttk.Entry(line_frame, textvariable=self.end_of_line, width=10)
        line_entry.pack(side=tk.LEFT, padx=(10, 0))
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Start Listening button
        self.start_btn = ttk.Button(buttons_frame, text="🎧 Bắt đầu nghe", 
                                   command=self.start_listening)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Start Loop Listening button
        self.loop_btn = ttk.Button(buttons_frame, text="🔁 Nghe liên tục", 
                                  command=self.start_loop_listening)
        self.loop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Stop button (initially hidden)
        self.stop_btn = ttk.Button(buttons_frame, text="⏹️ Dừng", 
                                  command=self.stop_listening,
                                  state="disabled")
        self.stop_btn.pack(side=tk.LEFT)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Sẵn sàng", 
                                     foreground="#666", font=("Arial", 10))
        self.status_label.pack(pady=(0, 10))
        
        # Log frame
        self.log_frame = ttk.LabelFrame(main_frame, text="Nhật ký", padding="10")
        self.log_frame.pack(fill=tk.BOTH, expand=True)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(self.log_frame, height=12, 
                                                 wrap=tk.WORD, font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
    def log_message(self, message):
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def update_status(self, message, color="#666"):
        self.status_label.config(text=message, foreground=color)
        
    def start_listening(self):
        self.log_message("🎧 Bắt đầu nghe...")
        
        thread = threading.Thread(target=self.single_listen_worker)
        thread.daemon = True
        thread.start()
        
    def start_loop_listening(self):
        self.is_loop_listening = True
        self.log_message("🔁 Bắt đầu nghe liên tục...")
        
        self.start_btn.config(state="disabled")
        self.loop_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        
        thread = threading.Thread(target=self.loop_listen_worker)
        thread.daemon = True
        thread.start()
        
    def stop_listening(self):
        self.is_loop_listening = False
        self.start_btn.config(state="normal")
        self.loop_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.update_status("Đã dừng", "red")
        
    def single_listen_worker(self):
        try:
            self.update_status("Đang nghe...", "blue")
            
            self._start_listening(
                end_of_line=self.end_of_line.get(),
                upper_first_char=False
            )
            
            self.update_status("Hoàn thành!", "green")
                
        except Exception as e:
            self.log_message(f"💥 Lỗi: {e}")
            self.update_status("Lỗi", "red")
            
    def loop_listen_worker(self):
        try:
            self.update_status("Đang nghe liên tục...", "blue")
            
            self._looping_run(
                auto_smart=self.smart_listening.get(),
                stop_flag=lambda: not self.is_loop_listening
            )
            
            self.update_status("Đã dừng", "red")
                
        except Exception as e:
            self.log_message(f"💥 Lỗi: {e}")
            self.update_status("Lỗi", "red")
        
    def _start_listening(self, end_of_line=None, upper_first_char=None):
        with self.mic as source:
            self.r.adjust_for_ambient_noise(source)
            try:
                self.log_message("listening...")
                audio = self.r.listen(source, phrase_time_limit=6)
                text = self.r.recognize_google(audio, language="vi-VN")
                
                if upper_first_char:
                    text = text[0].upper() + text[1:]
                    
                keyboard.write(f'{text} ')
                
                if end_of_line:
                    keyboard.press_and_release("BACKSPACE")
                    keyboard.write(end_of_line)
                    text = text.strip() + end_of_line
                    
                self.log_message(f"printed: {text}")
                
            except sr.UnknownValueError:
                self.log_message("you didn't say anything...")
            except sr.RequestError:
                self.log_message("internet error or API error")
            except Exception as e:
                self.log_message(f"Error: {e}")

    def _looping_run(self, auto_smart, stop_flag):
        with self.mic as source:
            self.r.adjust_for_ambient_noise(source)
            delay_times = 0
            event = None
            
            while not stop_flag() and self.is_loop_listening:
                if delay_times == 1:
                    keyboard.press_and_release("BACKSPACE")
                    keyboard.write(', ')
                    event = None
                if delay_times == 2:
                    keyboard.press_and_release("BACKSPACE")
                    keyboard.press_and_release("BACKSPACE")
                    keyboard.write('. ') 
                    event = "upper"
                    
                try:
                    self.log_message("listening...")
                    audio = self.r.listen(source, phrase_time_limit=6)
                    text = self.r.recognize_google(audio, language="vi-VN")
                    delay_times = 0
                    
                    if event == "upper":
                        text = text[0].upper() + text[1:]
                        
                    keyboard.write(f'{text} ')
                    self.log_message(f"printed: {text}")
                    
                except sr.UnknownValueError:
                    delay_times += 1
                    self.log_message(f"Không nghe rõ - delay_times: {delay_times}")
                except sr.RequestError:
                    self.log_message("internet error or API error")
                except Exception as e:
                    self.log_message(f"Error: {e}")
                    break

def main():
    root = tk.Tk()
    app = SpeechWriterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()