from langgraph.graph import MessagesState
from typing import Dict


class state(MessagesState):
    classification: str
    reasoning : str
    email_input: Dict