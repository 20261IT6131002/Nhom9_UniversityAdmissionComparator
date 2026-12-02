import tkinter as tk
from tkinter import ttk
import ttkbootstrap as tb

from app import theme


class HomePage(tb.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
