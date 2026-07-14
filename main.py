import tkinter as tk
from gui import TextToSpeechGUI


def main():
    root = tk.Tk()
    app = TextToSpeechGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()