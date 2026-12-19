import json
import os

def load_settings(settings_file):
    with open(settings_file, 'r') as f:
        settings = json.load(f)
    return settings

print(load_settings('settings.local.json'))