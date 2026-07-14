import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from text_to_speech import TextToSpeech
import os


class TextToSpeechGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("文本转语音工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.tts = TextToSpeech()

        self._create_widgets()
        self._setup_layout()

    def _create_widgets(self):
        self.main_frame = ttk.Frame(self.root, padding="10")

        self.text_label = ttk.Label(self.main_frame, text="输入文本：")
        self.text_area = scrolledtext.ScrolledText(self.main_frame, width=80, height=20)

        self.load_button = ttk.Button(self.main_frame, text="读取文本文件", command=self._load_text_file)
        self.clear_button = ttk.Button(self.main_frame, text="清空文本", command=self._clear_text)

        self.control_frame = ttk.LabelFrame(self.main_frame, text="语音设置", padding="10")

        self.voice_label = ttk.Label(self.control_frame, text="选择语音：")
        self.voice_var = tk.StringVar()
        self.voice_combo = ttk.Combobox(self.control_frame, textvariable=self.voice_var, state="readonly")

        self.rate_label = ttk.Label(self.control_frame, text="语速 (慢-快)：")
        self.rate_slider = ttk.Scale(self.control_frame, from_=50, to=300, orient=tk.HORIZONTAL,
                                     command=self._on_rate_change)
        self.rate_value = ttk.Label(self.control_frame, text="150")

        self.volume_label = ttk.Label(self.control_frame, text="音量 (小-大)：")
        self.volume_slider = ttk.Scale(self.control_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL,
                                       command=self._on_volume_change)
        self.volume_value = ttk.Label(self.control_frame, text="1.0")

        self.action_frame = ttk.Frame(self.main_frame)

        self.play_button = ttk.Button(self.action_frame, text="播放语音", command=self._play_audio)
        self.save_button = ttk.Button(self.action_frame, text="保存为MP3", command=self._save_mp3)

        self.status_label = ttk.Label(self.main_frame, text="就绪", relief=tk.SUNKEN, anchor=tk.W)

        self._populate_voices()

    def _setup_layout(self):
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.text_label.pack(anchor=tk.W, pady=(0, 5))
        self.text_area.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        button_row = ttk.Frame(self.main_frame)
        button_row.pack(fill=tk.X, pady=(0, 10))
        self.load_button.pack(side=tk.LEFT, padx=(0, 10))
        self.clear_button.pack(side=tk.LEFT)

        self.control_frame.pack(fill=tk.X, pady=(0, 10))

        control_grid = ttk.Frame(self.control_frame)
        control_grid.pack(fill=tk.X)

        self.voice_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.voice_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))

        self.rate_label.grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.rate_slider.grid(row=0, column=3, sticky=tk.W, padx=(0, 10), width=150)
        self.rate_value.grid(row=0, column=4, sticky=tk.W, padx=(0, 20))

        self.volume_label.grid(row=0, column=5, sticky=tk.W, padx=(0, 10))
        self.volume_slider.grid(row=0, column=6, sticky=tk.W, padx=(0, 10), width=150)
        self.volume_value.grid(row=0, column=7, sticky=tk.W)

        self.action_frame.pack(fill=tk.X, pady=(0, 10))
        self.play_button.pack(side=tk.LEFT, padx=(0, 10))
        self.save_button.pack(side=tk.LEFT)

        self.status_label.pack(fill=tk.X, side=tk.BOTTOM)

    def _populate_voices(self):
        voices = self.tts.get_voices()
        self.voice_combo['values'] = [f"{v['name']} ({v['lang']})" for v in voices]
        if voices:
            self.voice_combo.current(0)
            self.voice_combo.bind('<<ComboboxSelected>>', self._on_voice_change)

    def _on_voice_change(self, event):
        voices = self.tts.get_voices()
        index = self.voice_combo.current()
        if index >= 0 and index < len(voices):
            self.tts.set_voice(voices[index]['id'])
            self._update_status("语音已切换")

    def _on_rate_change(self, value):
        rate = int(float(value))
        self.tts.set_rate(rate)
        self.rate_value.config(text=str(rate))

    def _on_volume_change(self, value):
        volume = float(value)
        self.tts.set_volume(volume)
        self.volume_value.config(text=f"{volume:.1f}")

    def _load_text_file(self):
        file_path = filedialog.askopenfilename(
            title="选择文本文件",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, content)
                self._update_status(f"已加载文件: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("错误", f"读取文件失败: {e}")

    def _clear_text(self):
        self.text_area.delete(1.0, tk.END)
        self._update_status("文本已清空")

    def _play_audio(self):
        text = self.text_area.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("警告", "请输入或加载文本")
            return

        self._update_status("正在播放...")
        self.root.update_idletasks()

        try:
            self.tts.speak(text)
            self._update_status("播放完成")
        except Exception as e:
            messagebox.showerror("错误", f"播放失败: {e}")
            self._update_status("播放出错")

    def _save_mp3(self):
        text = self.text_area.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("警告", "请输入或加载文本")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存为MP3",
            defaultextension=".mp3",
            filetypes=[("MP3文件", "*.mp3"), ("所有文件", "*.*")]
        )

        if file_path:
            self._update_status("正在保存...")
            self.root.update_idletasks()

            success = self.tts.save_to_mp3(text, file_path)
            if success:
                self._update_status(f"已保存: {os.path.basename(file_path)}")
                messagebox.showinfo("成功", f"文件已保存到:\n{file_path}")
            else:
                messagebox.showerror("错误", "保存失败")
                self._update_status("保存出错")

    def _update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()