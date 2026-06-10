from typing import TypedDict, List, Annotated, Dict

from langchain.messages import AnyMessage
from langgraph.graph.message import add_messages
class state(TypedDict):
    messages : Annotated[List[AnyMessage], add_messages]
    email_input : Dict