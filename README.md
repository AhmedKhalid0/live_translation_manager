# Live Translation Manager

A comprehensive Frappe/ERPNext app for interactive, in-browser translation management.

## Features

- **Translation File Management**: Upload and manage ar.csv translation files
- **Live Translation Mode**: Interactive in-browser translation editing
- **Real-time Updates**: Instant translation updates without page reload
- **Role-based Access**: Secure access control for translators
- **CSV Management**: Automatic handling of translation files

## Installation

1. Get the app:
   ```bash
   bench get-app live_translation_manager
   ```

2. Install on site:
   ```bash
   bench --site [site-name] install-app live_translation_manager
   ```

## Usage

1. Assign "Translator" role to users who need translation access
2. Use "Translation File" DocType to manage ar.csv files
3. Click "Activate Translation Mode" in the navbar to start translating
4. Click on any translatable text to edit translations
5. Save translations to update the system immediately

## Requirements

- Frappe Framework
- System Manager or Translator role for access

## License

MIT