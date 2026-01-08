
import datetime as dt
import os
import httpx
from loguru import logger
import flet as ft
from dotenv import load_dotenv
load_dotenv()


BASE_API_URL = os.environ["BASE_API_URL"]
URL_INSERT = f"{BASE_API_URL}/signCheckIn/insert"
URL_MODIFY = f"{BASE_API_URL}/signCheckIn/modify"
URL_POST = URL_INSERT  # Default to insert


class Formulaire_Client(ft.Container):
    def __init__(self, client=None, *args, **kwargs):
        """_summary_

        Args:
            client (dict, optional): { nom, email, telephone, checkin, checkout, cb }
        """
        super().__init__(*args, **kwargs)
        
        self.client = client or { "nom": "", "email": "", "telephone": "",
            "checkin": dt.date.today(),
            "checkout": dt.date.today() + dt.timedelta(days=1),
            "cb": "" }

        # logger.debug(f"in formalaire.py : {self.client}")
        
        self.new_client = False if client else True
        
        # fields_list = ["nom", "email" , "telephone" , "checkin", "checkout", "cb"]
        
        client_checkin_str : str = str(self.client.get("checkin", dt.date.today()))
        self.checkin_dt : dt.date = dt.date.fromisoformat(client_checkin_str)
        # self.checkin_dt = self.client.get("checkin", dt.date.today())
        client_checkout_str = str(self.client.get("checkout", dt.date.today() + dt.timedelta(days=1)))
        self.checkout_dt : dt.date = dt.date.fromisoformat(client_checkout_str)
        # self.checkout_dt = self.client.get("checkout", dt.date.today() + dt.timedelta(days=1))
        
        self.nom = ft.TextField(label="Nom/Prénom", value=self.client.get("nom", ""))
        self.email = ft.TextField(label="Email", value=self.client.get("email", ""),
                                  keyboard_type=ft.KeyboardType.EMAIL,
                                  border_color=ft.Colors.RED if not self.client.get("email", "") else ft.Colors.GREEN)
        self.telephone = ft.TextField(label="Téléphone", value=self.client.get("telephone", ""),
                                      keyboard_type=ft.KeyboardType.PHONE,
                                      border_color=ft.Colors.RED if not self.client.get("telephone", "") else ft.Colors.GREEN)
        self.checkin = ft.TextField(
            label="Check-IN",
            value=str(self.checkin_dt), 
            icon=ft.Icons.CALENDAR_MONTH,
            on_click=lambda e: self.page.show_dialog(
                ft.DatePicker(
                    first_date=dt.date.today() - dt.timedelta(days=30),
                    current_date=self.checkin_dt,
                    help_text="Arrivé - Check-In",
                    on_change=self.handle_check_in_change
            ))
        )
        self.checkout = ft.TextField(
            label="Check-OUT",
            value=str(self.checkout_dt), 
            icon=ft.Icons.CALENDAR_MONTH,
            on_click=lambda e: self.page.show_dialog(
            ft.DatePicker(
                first_date=self.checkin_dt + dt.timedelta(days=1),
                # value = self.checkout_dt,
                help_text="Départ - Check-Out",
                on_change=self.handle_check_out_change
            ))
        )
        self.cb = ft.TextField(label="4 chiffres CB", value=self.client.get("cb", ""))
        
        
        self.form = ft.Column(controls=[
            self.nom,
            self.email,
            self.telephone,
            self.checkin,
            self.checkout,
            # self.cb,
        ])
        
        self.actions_button = ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[
            ft.TextButton(ft.Icon(ft.Icons.LOCK), on_click=lambda e: logger.debug("Lock clicked")),
            ft.TextButton(ft.Icon(ft.Icons.SAVE), on_click=self.save_form)
        ])
        
        self.content = ft.Column(controls=[
            self.actions_button,
            ft.Text("Formulaire Enregistrement Client", theme_style=ft.TextThemeStyle.HEADLINE_LARGE),
            self.form,
            ft.FilledButton("VALIDER", on_click=self.submit_form)
        ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10
        )
        
    
    def lock_form(self, e):
        pass
    
    async def save_form(self, e=None):
        """Save form data to API"""
        logger.debug(f"Client {self.nom.value} va être enregistrer dans la base de données.")
        logger.debug(f"checkin={self.checkin.value}, checkout={self.checkout.value}")

        payload = {
            "nom": self.nom.value,
            "email": self.email.value,
            "telephone": self.telephone.value,
            "checkin": self.checkin.value,
            "checkout": self.checkout.value,
            "cb": self.cb.value,
        }
        
        if not self.new_client:
            # payload["id"] = self.client.get("id", None)
            URL_POST = f"{URL_MODIFY}/{self.client.get('id')}"
        else:
            URL_POST = URL_INSERT
        
        try:
            # Send POST request
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    URL_POST,
                    json=payload,
                    timeout=10.0
                )
            
            if response.status_code == 200:
                logger.debug("Client enregistré avec succès.")

                self.page.snack_bar = ft.SnackBar(ft.Text("Client enregistré avec succès!"))
                self.page.snack_bar.open = True
            else:
                logger.error(f"Erreur: {response.text}")
                self.page.snack_bar = ft.SnackBar(ft.Text(f"Erreur: {response.text}"))
                self.page.snack_bar.open = True
                
        except Exception as ex:
            logger.error(f"URL = {URL_POST}")
            logger.error(f"Erreur de requête: {str(ex)}")
            self.page.snack_bar = ft.SnackBar(ft.Text(f"Erreur: {str(ex)}"))
            self.page.snack_bar.open = True
        
    
        
    def handle_check_in_change(self, e):
        self.checkin_dt = e.control.value.date()
        self.checkin.value = str(self.checkin_dt)
        self.update()

    def handle_check_out_change(self, e):
        self.checkout_dt = e.control.value.date()
        self.checkout.value = str(self.checkout_dt)
        self.update()
        
    async def submit_form(self, e=None):
        # Signature
        await self.save_form()
        self.parent.retour(e=None)
        