"""
Path utilities for Santa Delivery App
Ensures correct paths regardless of where the app is run from
"""
import os


def get_project_root():
    """Get the project root directory (where app.py is located)"""
    # This file is in utils/, so go one level up
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    return project_root


def get_data_path(filename):
    """Get absolute path to a data file"""
    return os.path.join(get_project_root(), 'data', filename)


# Pre-compute common paths
PROJECT_ROOT = get_project_root()
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
