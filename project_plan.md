# Project Plan - QR Code Generator

## Goal
A light, good-looking desktop tool for designing styled QR codes with a logo.

## Scope
- In: text, link, Wi-Fi, contact and email codes; module shapes; fills; center logo; PNG/SVG/JPEG export and clipboard; presets; a preset command line generator.
- Out: camera scanning, cloud services, accounts, databases.

## Architecture
`qr_designer/core` holds the logic, `qr_designer/ui` the Tkinter window, `qr_designer/config.py` the settings.

See `code_wiki.md` for details and `dev_rules.md` for the rules.
