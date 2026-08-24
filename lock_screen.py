import tkinter as tk
import time

class LockScreen:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Face Lock")

        self.root.attributes(
            "-fullscreen",
            True
        )

        self.root.attributes(
            "-topmost",
            True
        )

        self.root.configure(
            bg="black"
        )

        self.root.protocol(
            "WM_DELETE_WINDOW",
            lambda: None
        )

        self.create_ui()

    def create_ui(self):

        title = tk.Label(

            self.root,

            text="🔒 FACE LOCK",

            font=("Arial", 40, "bold"),

            fg="white",

            bg="black"
        )

        title.pack(
            pady=(180, 30)
        )

        self.status = tk.Label(

            self.root,

            text="Looking for you...",

            font=("Arial", 24),

            fg="white",

            bg="black"
        )

        self.status.pack()

        self.info = tk.Label(

            self.root,

            text="Look at the camera",

            font=("Arial", 16),

            fg="gray",

            bg="black"
        )

        self.info.pack(
            pady=20
        )

    def update_status(
        self,
        text
    ):

        self.status.config(
            text=text
        )

    def show(self):

        self.root.mainloop()


if __name__ == "__main__":

    screen = LockScreen()

    screen.show()