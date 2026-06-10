from Phase1.state import state
from Phase1.tools import send_email, Done
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, HumanMessage, ToolMessage
from Phase1.prompts import EMAIL_USER_PROMPT
from langgraph.graph import StateGraph, END, START
from typing import Literal 
from dotenv import load_dotenv
load_dotenv()


tools = [send_email, Done]
tools_with_name = {tool.name:tool for tool in tools}
#internally the decorator @tool adds a name attribute to the function, which is basically the name of the function, 
# in this case "send_email" and "Done". So we are creating a dictionary 
# with the name of the tool as the key and the tool itself as the value, 
# so that we can easily access the tool by its name.
llm = init_chat_model("google_genai:gemini-2.5-flash-lite")
llm_with_tools = llm.bind_tools(tools)

def llm_call(state : state):
    print("at the llm call node")
    print("the messages that we have in the state are : ", state["messages"])
    # email_user_prompt = HumanMessage(EMAIL_USER_PROMPT.format(email_to=state["email_input"]["to"], email_from=state["email_input"]["from"], email_subject=state["email_input"]["subject"], email_body=state["email_input"]["body"]))
    
    response = llm_with_tools.invoke(state["messages"])
    return {
        "messages": [response]
    }


def tool_call_node(state : state):
    print("at the tool call node")
    print("the messages that we have in the state are : ", state["messages"])
    response = []
    #why have we created this response array ? why not just return the tool response directly ? -> because there can be multiple tool calls in a single message, 
    # so we need to store all the tool responses in an array and return it at the end.
    last_message = state["messages"][-1]
    for tool in last_message.tool_calls:
        #how do we get to know which key would give us whether the tool was called or not ? -> meaning how did I get tool_calls?
        #the tool_calls is an attribute of the message object that is returned by the llm_with_tools.invoke() method.
        #to find it, click on message go to its defination which shows that it is made up AnyMessage class, go to its defination 
        #and we would find that it is a list of annotated Lists which contains SystemMessage, HumanMessage, etc
        #if we go to AIMessage which holds the response of the llm, there we can see that if any llm needs to make a tool call, it would be stored in the tool_calls attribute of the AIMessage object.
        tool_name = tool["name"]
        if tool_name == "Done":
            break
        tool_to_execute = tools_with_name[tool_name]
        tool_args = tool["args"]
        tool_response = tool_to_execute.invoke(tool_args)
        response.append(ToolMessage(content=tool_response, tool_call_id = tool["id"]))
        
    return {
        "messages": response #why not making it an array ? as we know message requires an array to append it -> because response 
        #is already an array that we created at the beginning of the function, so we can directly return it without making it an array again.
    }
def should_continue(state: state) -> Literal["tool_call_node", "END"]:
    print("at the should continue function")
    print("the messages that we have in the state are : ", state["messages"])

    last_message = state["messages"][-1]
    if not last_message.tool_calls:
        #if there are no tool calls in the last message, then we can end the workflow as there is nothing else to do.
        return "END"
    return "tool_call_node"



Agent_workflow = StateGraph(state)
Agent_workflow.add_edge(START, "LLM_CALL")
Agent_workflow.add_node("LLM_CALL", llm_call)
Agent_workflow.add_node("TOOL_CALL", tool_call_node)
Agent_workflow.add_conditional_edges(
    "LLM_CALL",
    should_continue,
    {
        "tool_call_node": "TOOL_CALL",
        "END": END
    }

)
Agent_workflow.add_edge("TOOL_CALL", "LLM_CALL")
Agent = Agent_workflow.compile()
