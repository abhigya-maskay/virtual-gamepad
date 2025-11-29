# Virtual Gamepad

A Python program that emulates a gamepad controller using keyboard input on Linux.

## Features

- Emulates a standard Xbox-style gamepad
- Maps keyboard keys to gamepad buttons, analog sticks, and triggers
- Configurable key mappings via YAML configuration
- Works with any game that supports gamepad input on Linux
- Built using evdev for low-level device creation

## Prerequisites

### NixOS Users

Enter the provided nix-shell environment:

```bash
nix-shell
```

The shell.nix file provides all necessary dependencies including evdev and python-xlib.

### Other Linux Distributions

Install required system packages:

```bash
# Ubuntu/Debian
sudo apt-get install linux-headers-$(uname -r) python3-dev

# Fedora/RHEL
sudo dnf install kernel-headers-$(uname -r) python3-devel

# Arch
sudo pacman -S linux-headers python
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd virtual-gamepad
```

2. For NixOS users:
```bash
nix-shell
```

3. For other systems, install with Poetry:
```bash
poetry install
```

## Usage

### Basic Usage

Run the virtual gamepad:

```bash
# From nix-shell (NixOS)
python -m virtual_gamepad.main

# Or with Poetry
poetry run virtual-gamepad

# With custom config
python -m virtual_gamepad.main -c myconfig.yaml

# With verbose logging
python -m virtual_gamepad.main -v
```

### Permissions

The program needs access to `/dev/uinput` to create virtual devices. You have several options:

1. **Add your user to the input group (recommended):**
```bash
sudo usermod -a -G input $USER
# Log out and back in for changes to take effect
```

2. **Create a udev rule:**
```bash
echo 'KERNEL=="uinput", MODE="0666", OPTIONS+="static_node=uinput"' | sudo tee /etc/udev/rules.d/99-uinput.rules
sudo udevadm control --reload-rules
```

3. **Run with sudo (not recommended):**
```bash
sudo python -m virtual_gamepad.main
```

## Default Key Mappings

| Keyboard Key | Gamepad Control | Description |
|-------------|-----------------|-------------|
| W, A, S, D | Left Stick | Movement |
| I, J, K, L | Right Stick | Camera/Look |
| Space | A Button | Jump/Accept |
| Left Shift | B Button | Crouch/Cancel |
| E | X Button | Interact |
| R | Y Button | Reload |
| Q | Left Shoulder | |
| F | Right Shoulder | |
| Left Ctrl | Left Trigger | Aim |
| 1 | Right Trigger | Shoot |
| Arrow Keys | D-Pad | Directional pad |
| Tab | Select | Menu/Map |
| Enter | Start | Pause |
| Escape | Guide | Home/System |
| 3 | Left Stick Click | Sprint |
| 4 | Right Stick Click | Melee |

## Configuration

The key mappings can be customized by editing the `config.yaml` file. Each mapping specifies:

- **type**: `button`, `axis`, or `trigger`
- **control**: The gamepad control to map to
- **value**: For axes and triggers, the value to set (-32767 to 32767 for axes, 0-255 for triggers)

Example configuration entry:
```yaml
w:
  type: axis
  control: left_y
  value: -32767  # Full up
```

### Save Default Configuration

To generate a default configuration file:

```bash
python -m virtual_gamepad.main --save-default-config myconfig.yaml
```

## Testing

Test your virtual gamepad with:

```bash
# List all input devices
ls /dev/input/

# Test with evtest
sudo evtest
# Select the "Virtual Gamepad" device

# Test with jstest (install joystick package first)
jstest /dev/input/js0
```

## Troubleshooting

### Permission Denied on /dev/uinput

- Make sure the uinput module is loaded: `sudo modprobe uinput`
- Check if /dev/uinput exists: `ls -la /dev/uinput`
- Follow the permissions setup in the Usage section

### Keyboard Events Not Captured

- The program uses X11 for keyboard capture, so it must be run in an X11 session
- Make sure you have focus on a window when pressing keys
- Some keys may be captured by the window manager

### Game Not Detecting Gamepad

- Check if the virtual gamepad appears in `/dev/input/`: `ls /dev/input/event*`
- Try running `sudo chmod 666 /dev/input/event*` temporarily for testing
- Some games may need to be restarted to detect new controllers

## Development

The project structure:

```
virtual-gamepad/
├── src/virtual_gamepad/
│   ├── __init__.py
│   ├── gamepad.py      # Virtual gamepad device management
│   ├── keyboard.py     # Keyboard input capture
│   ├── mapper.py       # Key-to-gamepad mapping logic
│   └── main.py         # Main application entry point
├── config.yaml         # Default configuration
├── shell.nix          # NixOS development environment
├── pyproject.toml     # Poetry project configuration
└── README.md
```

## License

This project is open source. Feel free to use and modify as needed.

## Author

Abhigya Maskay