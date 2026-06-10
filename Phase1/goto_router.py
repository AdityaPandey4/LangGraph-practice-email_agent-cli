from Phase1.state import state
from langgraph.types import Command
from Phase1.utils import email_extractore
from langchain.messages import SystemMessage, HumanMessage
from langchain.chat_models import init_chat_model
from Phase1.prompts import ROUTER_SYSTEM_PROMPT, ROUTER_USER_PROMPT, EMAIL_SYSTEM_PROMPT, EMAIL_USER_PROMPT
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Literal
load_dotenv()

class output_structure(BaseModel):
    classification: Literal["notify", "respond", "ignore"] = Field(description="The classification of the email, from the following : 'notify', 'respond', 'ignore'")
    reasoning: str = Field(description="the step by step reasoning for the classification")
llm = init_chat_model("google_genai:gemini-2.5-flash")
llm_with_structured_output = llm.with_structured_output(output_structure)
def goto_router(state: state):
    email_to, email_from, email_subject, email_body = email_extractore(state)
    system_prompt = SystemMessage(ROUTER_SYSTEM_PROMPT)
    user_prompt = HumanMessage(ROUTER_USER_PROMPT.format(email_to=email_to, email_from=email_from, email_subject=email_subject, email_body=email_body))
    response = llm_with_structured_output.invoke([system_prompt, user_prompt])
    if response.classification == "respond":
        print("respond decision")
        goto = "Agent_node"
        update = {
            "messages" : [SystemMessage(EMAIL_SYSTEM_PROMPT), HumanMessage(EMAIL_USER_PROMPT.format(email_to=email_to, email_from=email_from, email_subject=email_subject, email_body=email_body))],
            "classification": response.classification,
            "reasoning": response.reasoning
        
        }
        #goto helps us to remove any manual mapping that we do. 
        #if we look at the graph.py file, we can see that we have defined the edge from the router_node to the Agent_node with the condition that if should_route_to_agent returns true, then we go to the Agent_node, otherwise we go to the END node.
        #so instead of defining the edge with the condition, we can directly return the goto value from the router function, which would tell us where to go next in the workflow. 
        #this way we can remove any manual mapping that we do in the graph.py file and make it more flexible and dynamic, as we can directly control the flow of the workflow from the router function itself.
        #by just changing the goto value, we can change the flow of the workflow without having to change anything in the graph.py file, which is really powerful and makes our workflow more dynamic and flexible.
    else:
        goto = END
        update = {
            "classification": response.classification,
            "reasoning": response.reasoning
        }
    return Command(goto=goto, update=update)
    
