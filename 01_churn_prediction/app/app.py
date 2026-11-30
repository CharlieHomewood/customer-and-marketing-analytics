import os
import yaml

from pathlib import Path
from shiny import App, ui

APP_DIR = Path(__file__).resolve().parent
os.chdir(APP_DIR)

from pages.about import about_ui, about_server
from pages.churn_prediction import churn_prediction_ui, churn_prediction_server
from pages.model_overview import model_overview_ui, model_overview_server


with open(APP_DIR / "config.yml", "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)


ui = ui.page_fluid(

    ui.include_css(APP_DIR / "www/styles.css"),

    ui.navset_bar(
        churn_prediction_ui,
        model_overview_ui,
        about_ui,
        id="selected_navset_bar",
        title=config["app"]["title"],
    )
)


def server(input, output, session):
    churn_prediction_server(input, output, session)
    model_overview_server(input, output, session)
    about_server(input, output, session)


app = App(ui=ui, server=server)