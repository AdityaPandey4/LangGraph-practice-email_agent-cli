from langgraph.graph import StateGraph, END, START

from Phase1.state import state
from langgraph.types import Command
from Phase1.tools import send_email, Done
from langchain_core.messages import ToolMessage
from langchain.chat_models import init_chat_model

llm = init_chat_model("google_genai:gemini-2.5-flash")
tools = [send_email, Done]
tools_by_name = {tool.name : tool for tool in tools}
llm_with_tools = llm.bind_tools(tools)
def LLM_CALL(state : state):
    print(state["messages"])
    print("at llm call node ")
    response = llm_with_tools.invoke(state["messages"])
    
   #here we are not taking the last message to check the tool call is being called or not because the state has not yet been updated, and if we try to access it 
   # we will not have any tool_calls as the last update messages state would only have HumanMessage
    
    if not response.tool_calls:
        goto = END
        update= {"messages":[response]}

    else:
        goto = "TOOL_CALL"
        update = {"messages": [response]}

    return Command(goto=goto, update=update)

def TOOL_CALL(state: state):
    print("at tool call node")
    print("tool call state: ", state["messages"])
    goto = "LLM_CALL"
    last_message = state["messages"][-1]
    for each_tool_call in last_message.tool_calls:
        tools_response = []
        
        tool_name = each_tool_call["name"]
        if tool_name == "Done":
            goto = "END"
            tool_agrs = each_tool_call["args"]
            tool_function = tools_by_name[tool_name]
            tool_res = tool_function.invoke(tool_agrs)
            tool_message = ToolMessage(content=tool_res, tool_call_id = each_tool_call["id"])
            update = {"messages": [tool_message]}
            return Command(goto=goto, update=update)
        else:
            tool_agrs = each_tool_call["args"]
            tool_function = tools_by_name[tool_name]
            tool_res = tool_function.invoke(tool_agrs)
            tool_message = ToolMessage(content=tool_res, tool_call_id = each_tool_call["id"])           
            tools_response.append(tool_message)
            update = {"messages": tools_response}
            return Command(goto=goto, update=update)
goto_AgentWorkflow = StateGraph(state)
goto_AgentWorkflow.add_edge(START, "LLM_CALL")
goto_AgentWorkflow.add_node("LLM_CALL", LLM_CALL)
goto_AgentWorkflow.add_node("TOOL_CALL", TOOL_CALL)

goto_Agent = goto_AgentWorkflow.compile()
