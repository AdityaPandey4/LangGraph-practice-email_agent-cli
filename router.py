from state import state
from utils import email_extractore
from langgraph.graph import END
from langgraph.types import Command
from langchain.messages import AIMessage, HumanMessage
from langgraph.types import interrupt
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from typing import Literal
from prompts import EMAIL_USER_PROMPT, ROUTER_SYSTEM_PROMPT, ROUTER_USER_PROMPT, EMAIL_SYSTEM_PROMPT, EMAIL_USER_PROMPT_WITH_FEEDBACK
from langchain.messages import AIMessage, SystemMessage, HumanMessage
from dotenv import load_dotenv
load_dotenv()
llm = init_chat_model("google_genai:gemma-4-26b-a4b-it")

class structured_output(BaseModel):
    classification :  Literal["respond","notify","ignore"] = Field(description="classification of the email based on the content")
    reasoning : str = Field("Brief reasoning behind the classification given to the email")

llm_with_structured_output = llm.with_structured_output(structured_output)

def router(state:state):

    email_to, email_from, email_subject, email_body = email_extractore(state) 
    system_prompt = SystemMessage(content=ROUTER_SYSTEM_PROMPT)
    user_prompt = HumanMessage(content=ROUTER_USER_PROMPT.format(email_to = email_to, email_from = email_from, email_subject = email_subject, email_body = email_body))
    Agent_system_prompt = SystemMessage(content= EMAIL_SYSTEM_PROMPT )
    Agent_user_prompt = HumanMessage(content = EMAIL_USER_PROMPT.format(email_to =email_to, email_body = email_body, email_from = email_from, email_subject = email_subject) )
    response = llm_with_structured_output.invoke([system_prompt, user_prompt])
    if response.classification == "notify":
        user_response = interrupt(f'''The email has been classified as {response.classification}, how would you like to proceed ?
                                  choose the following :
                                  1. ignore 
                                  2. response 
                                  3. response with feedback    
                                  ''')
        if user_response == "1":
            goto = "END"
            update = {"messages": [response, HumanMessage(content= user_response)], "classification":response.classification, "reasoning": response.reasoning}
            return Command(goto=goto, update=update)
        if user_response == "2":

            goto = "Agent"
            update = {"messages":[Agent_system_prompt, Agent_user_prompt], "classification":response.classification,"reasoning":response.reasoning}
            return Command(goto=goto, update=update)
        else:
            user_feedback = interrupt("Provide your Feedback")
            
            Agent_user_prompt_with_feedback = HumanMessage(content= EMAIL_USER_PROMPT_WITH_FEEDBACK.format(email_to = email_to, email_from = email_from, email_subject = email_subject, email_body = email_body, userFeedBack = user_feedback))

            goto = "Agent" 
            update = {"messages": [Agent_system_prompt, Agent_user_prompt_with_feedback],"classification":response.classification,"reasoning":response.reasoning}
            return Command(goto=goto, update=update)
    if response.classification == "ignore":
        goto = "END"
        update = {"classification": response.classification, "reasoning":response.reasoning} 
        return Command(goto=goto, update=update)
    else:
        goto = "Agent"
        update = {"messages":[Agent_system_prompt, Agent_user_prompt],"classification":response.classification,"reasoning":response.reasoning}
        return Command(goto=goto, update=update)