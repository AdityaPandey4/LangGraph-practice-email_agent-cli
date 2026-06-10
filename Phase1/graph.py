from langgraph.graph import START, StateGraph, END
from Phase1.state import state
# from router import router
from Phase1.goto_router import goto_router
# from Agent import Agent
from Phase1.goto_Agent import goto_Agent

# def should_route_to_agent(state: state) -> bool:
#     #this function is used to determine whether we should route the email to the agent or not, based on the classification of the email.
#     if state["classification"] == "respond":
#         return True
#     else:
#         return False

#This is commented out as we are using goto_router instead of router node which gives us more flexibility and control over the flow of the workflow, as we can directly 
# return the goto value from the router function, which would tell us where to go next in the workflow, without having to define any conditional edges in the graph.py file,
#  which makes our workflow more dynamic and flexible.

workflow = StateGraph(state)
workflow.add_node("router_node", goto_router)
workflow.add_edge(START, "router_node")
workflow.add_node("Agent_node", goto_Agent)


complete_workflow = workflow.compile()

if __name__ == "__main__":
    initial_state = {
        "email_input": {
            "to": "example@gmail.com",
            "from": "test@gmail.com",
            "subject": "Meeting Request",
            "body": "Hi, I would like to schedule a meeting to discuss the project updates."
        }
    }
    response = complete_workflow.invoke(initial_state)
    print(response)