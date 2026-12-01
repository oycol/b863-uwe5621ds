#!/usr/bin/env python3
"""Patch the MAC-file path in the Armbian arm64 hciattach_opi. No in-place writes."""
import argparse
import hashlib
from pathlib import Path

SOURCE_SHA256 = 'd0dbdabbadd181155a151c1f8e9aba19c3727e6243e841216f238b9bacf9111d'
OLD = b'/sys/class/addr_mgt/addr_bt\0'
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('source', type=Path)
p.add_argument('output', type=Path)
p.add_argument('--address-file', default='/run/uwe-bt/mac')
a = p.parse_args()
image = a.source.read_bytes()
name = a.address_file.encode('ascii') + b'\0'
if hashlib.sha256(image).hexdigest() != SOURCE_SHA256 or image.count(OLD) != 1:
    p.error('unsupported input binary')
if not name.startswith(b'/') or len(name) > len(OLD) or name.count(b'\0') != 1:
    p.error('address-file must be absolute and fit in the original string')
with a.output.open('xb') as f:
    f.write(image.replace(OLD, name.ljust(len(OLD), b'\0')))
a.output.chmod(0o700)
