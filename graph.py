from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from router import router
from state import state
from langgraph.types import Command
overall_workflow = StateGraph(state)

overall_workflow.add_node("Router", router)
overall_workflow.add_edge(START, "Router")
checkpointer = InMemorySaver()
workflow = overall_workflow.compile(checkpointer=checkpointer)

if __name__ == "__main__":
    config = {"configurable":{"thread_id": "1"}}
    config2 = {"configurable":{"thread_id": "2"}}
    initial_state = {
            "email_input": {
                "to": "example@gmail.com",
                "from": "test@gmail.com",
                "subject": "Meeting Request",
                "body": "Hi, I would like to schedule a meeting to discuss the project updates."
            }
        }
    response1 = workflow.invoke(initial_state, config)
    response2 = workflow.invoke(initial_state, config2)
    snapshot = workflow.get_state(config)
    print(snapshot)

    continuation = workflow.invoke(Command(resume="This is thread 1"), config)
    
    snapshot = workflow.get_state(config)
    print(snapshot)
