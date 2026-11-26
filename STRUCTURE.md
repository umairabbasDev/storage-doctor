# Project structure

```text
storage-doctor/
├── main.py                    Entry point: app, logging, theme, window
├── storage/                   Pure Python (no Qt), used by GUI and helper
│   ├── models.py              Disk, Volume, Protection, DiskKind
│   ├── lsblk.py               Run/parse `lsblk -J -b` (old and new formats)
│   ├── classify.py            Disk kind, external vs internal (SD vs eMMC via sysfs)
│   ├── protection.py          Which disks are LOCKED / CAUTION / allowed
│   ├── filesystems.py         Supported filesystems, mkfs commands, label rules
│   ├── paths.py               Partition naming, path validation
│   └── units.py               Size formatting
├── helper/                    The only code that runs as root
│   ├── usbdoctor_helper.py    Entry point started via `pkexec python3 -I …`
│   ├── cli.py                 Arguments, re-validation of the target disk
│   ├── protocol.py            JSON-lines messages and exit codes
│   ├── system.py              Running tools, unmounting, udev settle
│   ├── disk_ops.py            Wipe → partition table → partition → mkfs
│   └── image_writer.py        ISO writing with progress and cancel
├── core/                      Qt services (all asynchronous)
│   ├── device_scanner.py      lsblk in a QProcess
│   ├── device_watcher.py      udev events + /proc/self/mounts changes
│   ├── operations.py          OperationSpec builders
│   ├── operation_runner.py    Runs the helper, relays progress/result
│   ├── logging_setup.py       Rotating log file + bridge to the log panel
│   ├── autostart.py           ~/.config/autostart entry ("Start at login")
│   └── single_instance.py     One copy per user; later launches show its window
├── ui/
│   ├── main_window.py         Wires everything together
│   ├── action_controller.py   Button → confirmation → running operation
│   ├── tray.py                Tray icon, menu, notifications; X hides to tray
│   ├── theme/                 Palette tokens (light/dark) and stylesheet
│   ├── animations.py          fade_in / fade_out / animate_height / tween
│   ├── icons.py               Painted device and status icons
│   ├── qt_helpers.py
│   ├── widgets/               Generic widgets: Badge, Radar, Spinner, Toasts…
│   ├── components/            Header, device list/cards, details, actions, log
│   └── dialogs/               Format, confirm, progress, close-while-busy
└── tests/                     unittest suite for storage/ and helper/
```

## How an action flows

1. `ActionController` shows a confirmation (`FormatDialog`, `ConfirmDialog`).
2. It builds an `OperationSpec` and starts an `OperationRunner`.
3. The runner starts `pkexec python3 -I helper/usbdoctor_helper.py <op> --device … --expect-size … --expect-serial …`. Unmounting first tries without root through udisks.
4. The helper re-reads `lsblk`, checks the drive is still the same one (same size and serial) and not protected, then does the work. It reports `stage`, `progress`, `log` and `result` lines.
5. The `OperationDialog` animates the progress. When the helper finishes, the list is rescanned.

## Safety rules

The rules live in `storage/protection.py` and are covered by `tests/test_protection.py`. The GUI and the root helper evaluate the same rules, so a stale window can never erase a protected disk.

## Conventions

- Keep files small and single-purpose (under ~200 lines).
- Don't hard-code colors. Use `ui.theme.color("token")` or the stylesheet tokens.
- Don't make blocking calls on the GUI thread. Use `QProcess` or the helper.
- Layouts must fit at the 460 px minimum width without horizontal scrolling:
  - Use `ElidedLabel` for one-line names.
  - Use `setWordWrap(True)` for sentences.
  - Pass paths through `qt_helpers.breakable()` so they can wrap.
  - `AdaptiveSplitter` stacks the drive list above the details below 720 px.
  - `ActionGrid` drops to one column below 460 px.
