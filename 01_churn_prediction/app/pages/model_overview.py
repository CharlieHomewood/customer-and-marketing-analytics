import os
import pickle

from pathlib import Path
from shiny import ui


APP_DIR = Path(__file__).resolve().parent
os.chdir(APP_DIR)

with open("../model/best_model.pkl", "rb") as f:
    best_model = pickle.load(f)

words = best_model["model_name"].replace("_", " ").split()
model_name = words[0].upper() + " " + words[1].title()

model_overview_ui = ui.nav_panel(
    "Model Overview",
    model_name
)


def model_overview_server(input, output, session):
    pass