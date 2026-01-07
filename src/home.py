import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

import asyncio
import datetime as dt

import flet as ft


def main(page: ft.Page):
    page.title = "Routes Example"

    page.add(ft.Text("Home Page", size=30))


if __name__ == "__main__":
    ft.app(main)