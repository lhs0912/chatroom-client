
# Chatroom Client — Python GUI

A graphical TCP chatroom client developed in Python using Tkinter, designed to communicate with a multithreaded Rust server through a custom Application Layer Protocol.

Developed as part of CMPT 352 — Computer Networks at Westminster University.

## Project Overview

This project provides a graphical interface for interacting with a Rust-based chatroom server without requiring users to understand the underlying communication protocol.

The client translates user interactions into protocol commands and displays incoming messages and server responses in a user-friendly interface.

## Features

- Graphical user interface
- Custom server address
- Username registration
- Public messaging
- Private messaging
- Real-time message reception
- Membership notifications
- Protocol status code handling
- UTF-8 and emoji support
- Graceful disconnection
- Multithreaded communication
- Docker server compatibility

## Technologies

- Python 3.12
- Tkinter
- TCP/IP
- Socket Programming
- Multithreading
- Queue
- Object-Oriented Programming
- Conda
- Docker
- Git and GitHub

## Project Structure

```text
chatroom-client/
├── client.py
├── environment.yml
├── .gitignore
└── README.md
```

## Architecture

The application communicates with a Rust server through TCP on port 3500.

A background thread handles incoming network messages, while a thread-safe queue transfers server responses to the graphical interface.

This architecture allows users to send and receive messages without blocking the GUI during normal message reception.

## Installation

### Prerequisites

- Python 3.12
- Tkinter
- Conda (recommended)
- A running Rust chatroom server

### Configure the Environment

```bash
conda env create -f environment.yml
conda activate chatroom
```

No additional Python packages are required.

## Running the Application

Start the Rust chatroom server before launching the client.

Run the Python application:

```bash
python client.py
```

Enter the server address and your username.

For local connections, use:

```text
127.0.0.1
```

The default server port is 3500.

## Using the Chatroom

1. Enter the server address.
2. Enter a username.
3. Click Join Chatroom.
4. Select Everyone or Private.
5. Enter a recipient username for private messages.
6. Type a message and click Send.
7. Click Disconnect to leave the chatroom.

## Application Layer Protocol

| Command | Description |
|---|---|
| JOIN username | Join the chatroom |
| EXIT | Leave the chatroom |
| PUBLIC message | Send a public message |
| PRIVATE username message | Send a private message |
| JOINED username | Membership notification |
| LEFT username | Departure notification |

All commands are encoded using UTF-8 and terminated with CRLF.

The client translates graphical user interactions into these protocol commands automatically.

## Docker Compatibility

The client can communicate with the Rust server running inside a Docker container.

From the Rust server project directory:

```bash
docker build -t chatroom-server .
```

```bash
docker run --rm -it \
-p 127.0.0.1:3500:3500 \
--name chatroom-server chatroom-server
```

The Python client runs independently outside the container.

## Security

This client communicates using unencrypted TCP and is intended for educational purposes.

A separate TLS implementation provides encrypted communication and server certificate verification:

https://github.com/lhs0912/chatroom-tls

## AI Assistance and Learning Outcomes

AI assistance was used as an interactive learning and development tool throughout this project.

Development was completed incrementally, beginning with a basic TCP connection before implementing chatroom membership, graphical interfaces, message handling, and concurrent communication.

Key learning outcomes included:

- Socket programming in Python
- Communication between Python and Rust
- Application Layer Protocol implementation
- GUI development with Tkinter
- Object-oriented programming
- Multithreaded communication
- Thread-safe queues
- UTF-8 encoding and message framing
- Network error handling
- Docker-based server deployment
- Python environment management

A development challenge involved resolving a Tkinter compatibility issue on macOS by configuring an isolated Conda environment with Python 3.12.

## Author

Larissa Helena Silveira

Computer Science — Westminster University

CMPT 352 — Computer Networks

Fall 2026
