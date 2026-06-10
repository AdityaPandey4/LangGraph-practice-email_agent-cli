from Phase1.state import state
from pydantic import BaseModel, Field
from langchain.messages import SystemMessage, HumanMessage
from langchain.chat_models import init_chat_model
from typing import Literal
from Phase1.utils import email_extractore
from Phase1.prompts import ROUTER_SYSTEM_PROMPT, ROUTER_USER_PROMPT, EMAIL_SYSTEM_PROMPT, EMAIL_USER_PROMPT
from dotenv import load_dotenv
load_dotenv()
class output_structure(BaseModel):
    classification: Literal["notify", "respond", "ignore"] = Field(description="The classification of the email, from the following : 'notify', 'respond', 'ignore'")
    reasoning: str = Field(description="the step by step reasoning for the classification")

llm = init_chat_model("google_genai:gemini-2.5-flash-lite")
llm_with_structured_output = llm.with_structured_output(output_structure)

def router(state: state):
    email_to, email_from, email_subject, email_body = email_extractore(state)
    system_prompt = SystemMessage(ROUTER_SYSTEM_PROMPT)

    # SystemMessage basically converts the string into a message object, which can be written as {"role": "system", "content": ROUTER_SYSTEM_PROMPT}
    # HumanMessage does the same thing but with the role of "user"

    user_prompt = HumanMessage(ROUTER_USER_PROMPT.format(email_to=email_to, email_from=email_from, email_subject=email_subject, email_body=email_body))
    response = llm_with_structured_output.invoke([system_prompt, user_prompt])
    if response.classification == "notify":

        print("The user has been notified about the email")
        return {"classification": response.classification, "reasoning": response.reasoning}
    elif response.classification == "ignore":
        print("The email has been ignored")
        return {"classification": response.classification, "reasoning": response.reasoning}
    else:
        #its important to notice that we are only defining the system prompt for the Agent node and not the User prompt because the user prompt should 
        #be given to LLM at the node, though we could have given it here as well but it would be less flexible as we are defining the user prompt at the router 
        # level and not at the Agent level, which means that if we want to change the user prompt for the 
        # Agent node, we would have to change it here in the router function as well, which is not ideal. 
        # So its better to define the user prompt at the Agent level and not at the router level.
        email_system_prompt = SystemMessage(EMAIL_SYSTEM_PROMPT)
        email_user_prompt = HumanMessage(EMAIL_USER_PROMPT.format(email_to=email_to, email_from=email_from, email_subject=email_subject, email_body=email_body))
        
        print("we need to respond to the email")
        return {
            "messages" : [email_system_prompt, email_user_prompt],
            "classification": response.classification,
            "reasoning": response.reasoning
        }