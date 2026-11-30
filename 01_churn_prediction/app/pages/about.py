from shiny import ui


about_ui = ui.nav_panel(
    "About", 
    "Panel C content"
)


def about_server(input, output, session):
    pass