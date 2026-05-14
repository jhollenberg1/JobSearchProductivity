import os
from dotenv import load_dotenv

load_dotenv()

from src.sync import run_sync

if __name__ == "__main__":
    run_sync()
