import streamlit as st
from pathlib import Path
from istamer.infrastructure.database import Database
from istamer.infrastructure.seed import seed
from istamer.application.services import Services
from istamer.ui.presentation import render
st.set_page_config(page_title='Istamer | استمرّ',page_icon='🟢',layout='wide')
@st.cache_resource
def service():
    db=Database(Path('data')/'demo.sqlite3'); seed(db); return Services(db)
render(service())
