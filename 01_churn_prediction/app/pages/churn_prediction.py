import os

from dotenv import load_dotenv
from pathlib import Path
from shiny import ui, render
from sqlalchemy import create_engine


load_dotenv()

engine = create_engine(os.getenv("DATABASE_URL"))

with open("sql/sample_random_customer.sql", "r") as f:
    query = f.read()


churn_prediction_ui = ui.nav_panel(
    "Churn Prediction", 
    ui.div(
        ui.input_task_button(
            "generate_customer_profile", 
            "Randomise Customer",
            class_="btn-generate-customer-profile"
        ),
        style="""
        display: flex; 
        justify-content: center; 
        align-items: center;
        """
    ),
    ui.layout_columns(
        ui.card(
            ui.card_header("This is a header"),
            ui.card_body(

            ),
            ui.card_footer("This is a footer"),
            full_screen=True
        ),
    ui.layout_column_wrap(
        ui.card(
            ui.card_header("This is a header"),
            ui.card_body(

            ),
            ui.card_footer("This is a footer"),
            full_screen=True
        ),
        ui.card(
            ui.card_header("This is a header"),
            ui.card_body(

            ),
            ui.card_footer("This is a footer"),
            full_screen=True
        ),
        width="100%"
    ),
        col_widths=[6, 6],
        height="100vh"
    )
)


def churn_prediction_server(input, output, session):
    @render.table
    def customer_bio_table():
        pass
    pass