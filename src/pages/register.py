import asyncio
import os
import sys
from pathlib import Path
from unittest import result
from fastapi.concurrency import run_in_threadpool
import httpx
from loguru import logger
from dotenv import load_dotenv
load_dotenv()

from .views.navigation import My_Navigation
from .views.formulaire import Formulaire_Client
from .views.menu import appbar



# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import Depends
import flet as ft

import datetime as dt

# -> Urls to be created:
# * '/register/client'

async def fetch_clients(client_id: int = None, actif: bool = False):
    """Fetch clients from API
    If client_id or actif
    RETURN CLIENT
    Else: RETURN LIST OF CLIENTS
    """
    BASE_API_URL = os.getenv("BASE_API_URL", "http://localhost:8301")
    if client_id:
        URL_API_CLIENT = f"{BASE_API_URL}/signCheckIn/client/{client_id}"
    elif actif:
        URL_API_CLIENT = f"{BASE_API_URL}/signCheckIn/active_client"
    else:
        URL_API_CLIENT = f"{BASE_API_URL}/signCheckIn/list"
    
    try:
        logger.debug("Fetching clients from API...")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                URL_API_CLIENT,
                timeout=10.0
            )
        
        if response.status_code == 200:
            data = response.json()
            # logger.debug(f"DATA: {data.get('data')}")
            return data.get("data", [])
        else:
            logger.error(f"Erreur API: {response.status_code} - {response.text}")
            return []
    except Exception as ex:
        logger.error(f"Erreur requête GET: {str(ex)}")
        return []

class Register_Client(ft.View):
    def __init__(self, route: str = "/register", actif: bool = False, *args, **kwargs):
        super().__init__(route=route, *args, **kwargs)
        
        self.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        
        self.actif = actif
        self.appbar = appbar
        
        # TODO: Vérifier que le client actif existe bien
        
        self.loader = ft.ProgressRing(width=16, height=16, stroke_width=2)

        self.controls = [
            self.loader,
        ]
    
    def did_mount(self):
        self.page.run_task(self.load_form)
    
    async def load_form(self):
        if not self.actif:
            self.formulaire = Formulaire_Client()
            self.controls.append(self.formulaire)
            self.loader.visible = False
        else:
            data = await fetch_clients(actif=True)
            if data:
                client = data[0]
                logger.debug(f"Active client data for registration: {client}")
                self.formulaire = Formulaire_Client(client=data[0])
                # self.formulaire = ft.Text(client.get("nom"))
                self.controls.append(self.formulaire)
                self.loader.visible = False
            else:
                logger.error("No active client found for registration.")
        self.update()

    def retour(self, e=None):
        asyncio.create_task(self.page.push_route("/"))

class Main_Page(ft.View):
    def __init__(self, route: str = "/", *args, **kwargs):
        super().__init__(route=route, *args, **kwargs)
        
        self.vertical_alignment = ft.MainAxisAlignment.CENTER
        self.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        # self.start_button = ft.Button("Commencer l'enregistrement", on_click=self.start_registration)
        
        self.appbar = appbar
        self.start_button = ft.Button("Commencer l'enregistrement", on_click=self.start_registration)
        
        self.call_reception_text = ft.Text("Veuillez appeler le réceptionniste pour commencer l'enregistrement.", visible=False)
        
        self.controls = [
            ft.Column(alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                      controls=[
                self.start_button,
            ]),
            self.call_reception_text
        ]
    
    async def start_registration(self, e):
        # Appel API pour récupérer le client actif
        data = await fetch_clients(actif=True)
        if data:
            client = data[0]
            logger.debug(f"Active client found: {client}")
            # Navigate to the registration page with the client data
            await self.page.push_route("/register")
        else:
            # Show the temporary text for 10 seconds
            asyncio.create_task(self._show_call_reception_text())

            
    async def _show_call_reception_text(self):
        self.call_reception_text.visible = True
        self.update()
        await asyncio.sleep(10)
        self.call_reception_text.visible = False
        self.update()

class Register_Client_List(ft.View):
    def __init__(self, route: str = "/list", *args, **kwargs):
        super().__init__(route=route, *args, **kwargs)
        self.appbar = appbar
        
        self.loader = ft.ProgressRing(width=16, height=16, stroke_width=2)
        
        self.table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Nom")),
                ft.DataColumn(ft.Text("Email")),
                ft.DataColumn(ft.Text("Téléphone")),
                ft.DataColumn(ft.Text("Check-IN")),
                ft.DataColumn(ft.Text("Check-OUT")),
                ft.DataColumn(ft.Text("CB")),
            ],
            rows=[]
        )
        
        self.list_clients = ft.Column(visible=False, controls=[
            ft.Text("Client List", size=30, weight="bold"),
            ft.IconButton(ft.Icons.REFRESH, on_click=self.refresh_data),
            ft.ListView(
                controls=[self.table],
                expand=True,
            ),
        ])
            
        self.controls = [
            self.loader,
            self.list_clients,
        ]
    
    def did_mount(self):
        self.page.run_task(self.load_clients_async)
        
        
    
    async def load_clients_async(self):
        """Load clients into table"""
        rows = await fetch_clients()
        self.table.rows.clear()
        self.list_clients.visible = True
        self.loader.visible = False
        if rows:
            logger.debug(f"Loading {len(rows)} clients into table...")
            for row in rows:
                self.table.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(str(row.get("nom", ""))),),
                            ft.DataCell(ft.Text(str(row.get("email", "")))),
                            ft.DataCell(ft.Text(str(row.get("telephone", "")))),
                            ft.DataCell(ft.Text(str(row.get("checkin", "")))),
                            ft.DataCell(ft.Text(str(row.get("checkout", "")))),
                            ft.DataCell(ft.Text(str(row.get("cb", "")))),
                        ]
                    )
                )
        self.update()
    
    def refresh_data(self, e):
        """Refresh button handler"""
        logger.debug("Refreshing client list...")
        asyncio.create_task(self.load_clients_async())
        self.update()
        
        
        