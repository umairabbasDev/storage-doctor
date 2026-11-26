"""
Privileged helper for USB Doctor PRO.

The GUI never runs disk commands as root itself. It starts
`helper/usbdoctor_helper.py` once per action through pkexec (one password
prompt), and the helper re-validates the target disk before touching it.
"""
