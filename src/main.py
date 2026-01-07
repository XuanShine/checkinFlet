import warnings

from loguru import logger
warnings.filterwarnings("ignore", category=DeprecationWarning)
import flet as ft
from pages.register import Main_Page, Register_Client, Register_Client_List
from dotenv import load_dotenv
load_dotenv()




def main(page: ft.Page):
    page.title = "Routes Example"
    page.theme_mode = ft.ThemeMode.LIGHT

    print("Initial route:", page.route)

    async def open_settings(e):
        await page.push_route("/settings")

    def route_change():
        print("Route change:", page.route)
        page.views.clear()
        # BEGIN
        # page.views.append(
        #     # Register_Client_List(route="/")
        #     # Register_Client(route="/new")
        #     Register_Client(route="/tablet", actif=True)
        # )
        logger.debug(f"Route changed to: {page.route}")
        if page.route == "/":
            page.views.append(
                Main_Page(route="/")
                # Register_Client(route="/", actif=True)
            )
        elif page.route == "/register":
            page.views.append(
                Register_Client(route="/register", actif=True)
            )
        elif page.route == "/list":
            page.views.append(
                Register_Client_List(route="/list")
                # Register_Client(route="/list", actif=True)
            )
        elif page.route == "/reception":
            page.views.append(
                Register_Client(route="/reception", actif=False)
            )
        page.update()

    async def view_pop(e):
        if e.view is not None:
            print("View pop:", e.view)
            page.views.remove(e.view)
            top_view = page.views[-1]
            await page.push_route(top_view.route)

    page.on_route_change = route_change
    # page.on_view_pop = view_pop

    route_change()


if __name__ == "__main__":
    # ft.run(main, host="0.0.0.0", port=8000)
    ft.run(main)