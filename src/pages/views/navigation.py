import asyncio
import sys
from pathlib import Path
from fastapi.concurrency import run_in_threadpool
import httpx
from loguru import logger

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import Depends
import flet as ft

import datetime as dt


class My_Navigation(ft.NavigationBar):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.destinations = [
            ft.NavigationBarDestination(
                icon=ft.Icons.HOME,
                label="Accueil",
            ),
            ft.NavigationBarDestination(
                icon=ft.Icons.DESK,
                label="Enregistrement",
            )
        ]
        self.on_change = self.on_navigation_change
    
    def on_navigation_change(self, e):
        selected_index = e.control.selected_index
        if selected_index == 0:
            asyncio.create_task(self.page.push_route("/"))
        elif selected_index == 1:
            asyncio.create_task(self.page.push_route("/reception"))