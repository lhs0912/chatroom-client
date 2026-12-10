
import socket
import threading
import queue
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText

PORT = 3500

BACKGROUND = "#FAF7F9"
PINK = "#B84B80"
TEXT = "#292529"
GREEN = "#228B22"
PURPLE = "#8054B3"

STATUS_CODES = {
    "100": "Successfully joined the chatroom.",
    "101": "Username already taken.",
    "102": "Username is too long.",
    "103": "Invalid username.",
    "104": "Username cannot be empty.",
    "200": "Successfully disconnected.",
    "300": "Public message sent.",
    "301": "Public message is too long.",
    "400": "Private message sent.",
    "401": "Recipient not found.",
    "402": "Private message is too long.",
    "403": "Invalid recipient.",
    "500": "Invalid command."
}


class ChatroomClient:

    def __init__(self, root):
        self.root = root
        self.root.title("Chatroom Client")
        self.root.configure(bg=BACKGROUND)
        self.root.geometry("420x470")

        self.client = None
        self.connected = False
        self.disconnecting = False
        self.username = ""

        self.messages = queue.Queue()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

        self.show_login()
        self.root.after(100, self.process_messages)

    # Clear the current interface
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # Create the login screen
    def show_login(self):
        self.clear_window()

        self.root.geometry("420x470")
        self.root.resizable(False, False)

        container = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        container.pack(
            fill="both",
            expand=True,
            padx=40,
            pady=30
        )

        tk.Label(
            container,
            text="Chatroom",
            font=("Helvetica", 32, "bold"),
            bg=BACKGROUND,
            fg=TEXT
        ).pack(pady=(10, 5))

        tk.Label(
            container,
            text="Connect. Chat. Share.",
            font=("Helvetica", 13),
            bg=BACKGROUND,
            fg="#777777"
        ).pack(pady=(0, 30))

        tk.Label(
            container,
            text="Server address",
            bg=BACKGROUND,
            fg=TEXT
        ).pack(anchor="w")

        self.host_entry = tk.Entry(
            container,
            font=("Helvetica", 15)
        )

        self.host_entry.insert(0, "127.0.0.1")

        self.host_entry.pack(
            fill="x",
            ipady=8,
            pady=(5, 20)
        )

        tk.Label(
            container,
            text="Username",
            bg=BACKGROUND,
            fg=TEXT
        ).pack(anchor="w")

        self.username_entry = tk.Entry(
            container,
            font=("Helvetica", 15)
        )

        self.username_entry.pack(
            fill="x",
            ipady=8,
            pady=(5, 25)
        )

        self.join_button = tk.Button(
            container,
            text="Join Chatroom",
            command=self.join_chatroom,
            font=("Helvetica", 15, "bold"),
            bg=PINK,
            fg="white",
            highlightbackground=BACKGROUND
        )

        self.join_button.pack(fill="x", ipady=8)

        self.login_status = tk.Label(
            container,
            text="TCP Client · Port 3500",
            bg=BACKGROUND,
            fg="#888888"
        )

        self.login_status.pack(pady=15)

        self.username_entry.bind(
            "<Return>",
            lambda event: self.join_chatroom()
        )

    # Connect to the server
    def join_chatroom(self):

        if self.client is not None:
            return

        host = self.host_entry.get().strip()
        self.username = self.username_entry.get().strip()

        if not host or not self.username:
            messagebox.showerror(
                "Error",
                "Enter a server address and username."
            )
            return

        if "\r" in self.username or "\n" in self.username:
            messagebox.showerror("Error", "Invalid username.")
            return

        self.join_button.config(state="disabled")

        self.login_status.config(
            text="Connecting..."
        )

        threading.Thread(
            target=self.connect_worker,
            args=(host, self.username),
            daemon=True
        ).start()

    # Establish connection in a background thread
    def connect_worker(self, host, username):

        client = None

        try:
            client = socket.create_connection(
                (host, PORT),
                timeout=5
            )

            self.client = client

            command = f"JOIN {username}\r\n"

            client.sendall(command.encode("utf-8"))

            client.settimeout(None)

            self.receive_messages(client)

        except OSError as error:
            self.messages.put(
                ("error", str(error))
            )

        finally:
            if client:
                client.close()

            self.messages.put(
                ("disconnected", "")
            )

    # Receive messages from the Rust server
    def receive_messages(self, client):

        buffer = b""

        while True:

            data = client.recv(4096)

            if not data:
                break

            buffer += data

            # Process complete CRLF messages
            while b"\r\n" in buffer:

                line, buffer = buffer.split(
                    b"\r\n",
                    1
                )

                response = line.decode(
                    "utf-8",
                    errors="replace"
                )

                self.messages.put(
                    ("message", response)
                )

                if response in {
                    "101", "102", "103", "104", "200"
                }:
                    return

            if len(buffer) > 8192:
                raise OSError(
                    "Maximum response length exceeded."
                )

    # Process messages on the GUI thread
    def process_messages(self):

        try:
            while True:

                event, content = self.messages.get_nowait()

                if event == "message":
                    self.handle_response(content)

                elif event == "error":
                    messagebox.showerror(
                        "Connection error",
                        content
                    )

                elif event == "disconnected":

                    was_connected = self.connected

                    self.connected = False
                    self.disconnecting = False
                    self.client = None

                    if was_connected:
                        self.append_message(
                            "Disconnected from server.\n",
                            "system"
                        )

                        self.send_button.config(
                            state="disabled"
                        )

                        self.disconnect_button.config(
                            text="Return to Login",
                            state="normal",
                            command=self.show_login
                        )

                    else:
                        self.show_login()

        except queue.Empty:
            pass

        self.root.after(
            100,
            self.process_messages
        )

    # Translate protocol responses
    def handle_response(self, response):

        if response == "100":

            self.connected = True
            self.show_chat()

        elif response in {"101", "102", "103", "104"}:

            messagebox.showerror(
                "Join failed",
                STATUS_CODES[response]
            )

        elif response == "500" and not self.connected:

            messagebox.showerror(
                "Join failed",
                STATUS_CODES[response]
            )

            self.close_connection()

        elif response == "200":

            self.append_message(
                "Successfully exited the chatroom.\n",
                "system"
            )

        elif response in {"300", "400"}:

            self.status_label.config(
                text=STATUS_CODES[response]
            )

        elif response in STATUS_CODES:

            self.append_message(
                f"{STATUS_CODES[response]}\n",
                "error"
            )

        elif response.startswith("JOINED "):

            username = response[7:]

            self.append_message(
                f"{username} joined the chatroom.\n",
                "system"
            )

        elif response.startswith("LEFT "):

            username = response[5:]

            self.append_message(
                f"{username} left the chatroom.\n",
                "system"
            )

        elif response.startswith("PUBLIC "):

            content = response[7:]
            sender, _, message = content.partition(" ")

            self.append_message(
                f"{sender} · Public\n",
                "public"
            )

            self.append_message(
                f"{message}\n\n"
            )

        elif response.startswith("PRIVATE "):

            content = response[8:]
            sender, _, message = content.partition(" ")

            self.append_message(
                f"{sender} · Private\n",
                "private"
            )

            self.append_message(
                f"{message}\n\n"
            )

    # Create the chat screen
    def show_chat(self):

        self.clear_window()

        self.root.geometry("700x600")
        self.root.resizable(True, True)

        container = tk.Frame(
            self.root,
            bg=BACKGROUND
        )

        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        header = tk.Frame(
            container,
            bg=BACKGROUND
        )

        header.pack(fill="x", pady=(0, 15))

        tk.Label(
            header,
            text="Chatroom",
            font=("Helvetica", 26, "bold"),
            bg=BACKGROUND,
            fg=TEXT
        ).pack(side="left")

        self.disconnect_button = tk.Button(
            header,
            text="Disconnect",
            command=self.disconnect
        )

        self.disconnect_button.pack(side="right")

        tk.Label(
            container,
            text=f"Connected as {self.username}",
            bg=BACKGROUND,
            fg=GREEN
        ).pack(anchor="w", pady=(0, 10))

        # Chat history
        self.chat_history = ScrolledText(
            container,
            font=("Helvetica", 14),
            wrap="word",
            bg="white",
            fg=TEXT,
            relief="flat",
            padx=15,
            pady=15,
            state="disabled"
        )

        self.chat_history.pack(
            fill="both",
            expand=True
        )

        self.chat_history.tag_config(
            "system",
            foreground="#888888",
            justify="center"
        )

        self.chat_history.tag_config(
            "public",
            foreground=PINK,
            font=("Helvetica", 13, "bold")
        )

        self.chat_history.tag_config(
            "private",
            foreground=PURPLE,
            font=("Helvetica", 13, "bold")
        )

        self.chat_history.tag_config(
            "error",
            foreground="#C0392B"
        )

        # Message type selector
        options = tk.Frame(
            container,
            bg=BACKGROUND
        )

        options.pack(fill="x", pady=10)

        tk.Label(
            options,
            text="Send to:",
            bg=BACKGROUND,
            fg=TEXT
        ).pack(side="left")

        self.message_type = ttk.Combobox(
            options,
            values=["Everyone", "Private"],
            state="readonly",
            width=12
        )

        self.message_type.set("Everyone")

        self.message_type.pack(
            side="left",
            padx=10
        )

        self.message_type.bind(
            "<<ComboboxSelected>>",
            self.toggle_recipient
        )

        self.recipient_label = tk.Label(
            options,
            text="Username:",
            bg=BACKGROUND,
            fg=TEXT
        )

        self.recipient_entry = tk.Entry(
            options,
            width=18
        )

        # Message input
        input_frame = tk.Frame(
            container,
            bg=BACKGROUND
        )

        input_frame.pack(fill="x")

        self.message_entry = tk.Entry(
            input_frame,
            font=("Helvetica", 14)
        )

        self.message_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=8
        )

        self.message_entry.bind(
            "<Return>",
            lambda event: self.send_message()
        )

        self.send_button = tk.Button(
            input_frame,
            text="Send",
            command=self.send_message,
            bg=PINK,
            fg="white",
            highlightbackground=BACKGROUND
        )

        self.send_button.pack(
            side="right",
            padx=(10, 0),
            ipady=5
        )

        self.status_label = tk.Label(
            container,
            text="Ready to chat",
            bg=BACKGROUND,
            fg="#888888"
        )

        self.status_label.pack(
            anchor="w",
            pady=(8, 0)
        )

        self.message_entry.focus_set()

    # Show recipient field for private messages
    def toggle_recipient(self, event=None):

        if self.message_type.get() == "Private":

            self.recipient_label.pack(
                side="left"
            )

            self.recipient_entry.pack(
                side="left",
                padx=5
            )

        else:

            self.recipient_label.pack_forget()
            self.recipient_entry.pack_forget()

    # Append a message to the chat history
    def append_message(self, message, tag=None):

        self.chat_history.config(state="normal")

        if tag:
            self.chat_history.insert(
                tk.END,
                message,
                tag
            )
        else:
            self.chat_history.insert(
                tk.END,
                message
            )

        self.chat_history.config(state="disabled")

        self.chat_history.see(tk.END)

    # Translate GUI input into protocol commands
    def send_message(self):

        if not self.connected or self.disconnecting:
            return

        message = self.message_entry.get().strip()

        if not message:
            return

        if len(message) > 1000:
            messagebox.showerror(
                "Error",
                "Messages cannot exceed 1000 characters."
            )
            return

        if "\r" in message or "\n" in message:
            return

        if self.message_type.get() == "Private":

            recipient = self.recipient_entry.get().strip()

            if not recipient:
                messagebox.showerror(
                    "Error",
                    "Enter a recipient username."
                )
                return

            if not (
                recipient.isascii()
                and recipient.isalnum()
                and len(recipient) <= 16
            ):
                messagebox.showerror(
                    "Error",
                    "Invalid recipient username."
                )
                return

            command = f"PRIVATE {recipient} {message}\r\n"

        else:

            command = f"PUBLIC {message}\r\n"

        try:

            self.client.sendall(
                command.encode("utf-8")
            )

            self.message_entry.delete(
                0,
                tk.END
            )

        except OSError as error:

            messagebox.showerror(
                "Send failed",
                str(error)
            )

            self.close_connection()

    # Exit the chatroom
    def disconnect(self):

        if self.client and self.connected:

            try:
                self.client.sendall(b"EXIT\r\n")
                self.disconnecting = True

                self.send_button.config(
                    state="disabled"
                )

                self.disconnect_button.config(
                    state="disabled"
                )

            except OSError:
                self.close_connection()

    # Close the socket
    def close_connection(self):

        if self.client:

            try:
                self.client.shutdown(
                    socket.SHUT_RDWR
                )
            except OSError:
                pass

            self.client.close()

    # Close the application
    def close_application(self):

        if self.connected and not self.disconnecting:

            try:
                self.client.sendall(b"EXIT\r\n")
            except OSError:
                pass

        self.close_connection()

        self.root.destroy()


# Start the application
if __name__ == "__main__":

    root = tk.Tk()

    app = ChatroomClient(root)

    root.mainloop()
