# Project Structure

This document describes the refactored modular structure of USB Doctor PRO.

## Directory Structure

```
storage-doctor/
├── main.py                 # Application entry point
├── core/                   # Core business logic
│   ├── __init__.py
│   ├── device_manager.py   # Main device manager (orchestrates operations)
│   ├── device_model.py     # USBDevice data model
│   ├── device_monitor.py   # Device monitoring thread (udev)
│   └── device_operations.py # Device operations (format, unmount, etc.)
├── ui/                     # User interface modules
│   ├── __init__.py
│   ├── main_window.py      # Main window class
│   ├── theme.py            # Theme and styling
│   ├── animations.py       # Animation manager
│   └── components/         # UI components
│       ├── __init__.py
│       ├── sidebar.py      # Left sidebar component
│       ├── scanner_screen.py # Scanner screen component
│       ├── device_table.py  # Device table component
│       └── log_panel.py     # Log panel component
├── utils/                  # Utility modules
│   ├── __init__.py
│   ├── command_executor.py # Command execution utilities
│   └── safety_checker.py   # Safety checking utilities
└── [other files...]        # README, requirements.txt, etc.
```

## Module Descriptions

### Core Modules (`core/`)

- **`device_model.py`**: Defines the `USBDevice` class representing a USB/external storage device.
- **`device_monitor.py`**: Contains `DeviceMonitorThread` for monitoring USB device changes via udev.
- **`device_operations.py`**: Contains `DeviceOperations` class handling all device operations:
  - Unmounting devices
  - Formatting devices
  - Restoring full capacity
  - Creating bootable USB drives
- **`device_manager.py`**: Main `DeviceManager` class that orchestrates device detection, monitoring, and operations.

### UI Modules (`ui/`)

- **`main_window.py`**: Main `USBDoctorMainWindow` class that ties all UI components together.
- **`theme.py`**: Contains theme and styling functions (`apply_modern_theme`, `get_modern_stylesheet`).
- **`animations.py`**: Contains `AnimationManager` class for managing UI animations.

#### UI Components (`ui/components/`)

- **`sidebar.py`**: `Sidebar` component with actions and device info panel.
- **`scanner_screen.py`**: `ScannerScreen` component for the initial scanning view.
- **`device_table.py`**: `DeviceTable` component for displaying devices in a table.
- **`log_panel.py`**: `LogPanel` component for displaying activity logs.

### Utility Modules (`utils/`)

- **`command_executor.py`**: `CommandExecutor` class for executing system commands with proper error handling and logging.
- **`safety_checker.py`**: `SafetyChecker` class and utilities for preventing accidental modification of internal disks.

## Benefits of This Structure

1. **Separation of Concerns**: Each module has a single, well-defined responsibility.
2. **Maintainability**: Smaller, focused files are easier to understand and modify.
3. **Testability**: Individual components can be tested in isolation.
4. **Reusability**: Components can be reused or extended independently.
5. **Scalability**: Easy to add new features without cluttering existing code.

## Migration Notes

The old monolithic files (`ui.py`, `device_manager.py`, `utils.py`) have been split into the modular structure above. The application entry point (`main.py`) has been updated to use the new module structure.

All functionality remains the same - this is purely a structural refactoring for better code organization.

