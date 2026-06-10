from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from router import router
from state import state
from langgraph.types import Command
from router import router
from goto_Agent import goto_Agent
overall_workflow = StateGraph(state)

overall_workflow.add_node("Router", router)
overall_workflow.add_node("Agent", goto_Agent)
overall_workflow.add_edge(START, "Router")
checkpointer = InMemorySaver()
workflow = overall_workflow.compile(checkpointer=checkpointer)

if __name__ == "__main__":
    config = {"configurable":{"thread_id": "1"}}
    # config2 = {"configurable":{"thread_id": "2"}}
    # initial_state = {
            # "email_input": {
                # "to": "example@gmail.com",
                # "from": "test@gmail.com",
                # "subject": "Meeting Request",
                # "body": "Hi, I would like to schedule a meeting to discuss the project updates."
            # }
        # }
    # initial_state = {
        # "email_input": {
            # "to": "example@gmail.com",
            # "from": "test@gmail.com",
            # "subject": "Meeting Request",
            # "body": "Hi, I would like to schedule a meeting to discuss the project updates."
        # }
    # }

    # for notify node interrupt test.
    initial_state = {
    "email_input": {
        "to": "aditya@company.com",
        "from": "office-manager@startup.com",
        "subject": "Lunchroom Closure Tomorrow",
        "body": "Hi Team, please be advised that the lunchroom will be closed for deep cleaning tomorrow between 10:00 AM and 2:00 PM. Please plan your breaks accordingly. This is for your information only."
    }
    } 
    # Method 1 : Using Stream 
    # for chunk in workflow.stream(initial_state, config, stream_mode="values"):
    #     print(f"Streaming messages from agent {chunk}")

    #     snapshot = workflow.get_state(config)
    #     if snapshot.next:
    #         print(f"graph got interrupted at node {snapshot.next}")
    #         user = input("User Input required")
    #     print("resuming the graph")
    #     for chunk in workflow.stream(Command(resume=user), config):
    #         print(chunk)
 
    #Method 2 : Using standard invoke method 
    # response = workflow.invoke(initial_state, config)
    # snapshot = workflow.get_state(config)
    # print(snapshot)
    # while snapshot.next:
        
    #     print(f"graph got interrupted at node {snapshot.next}")
    #     user = input("user input required")

    #     workflow.invoke(Command(resume=user), config)

    #     snapshot = workflow.get_state(config)
    # print("workflow complete")


    # This for handling multiple interrupts

    inputs = initial_state
    while True :
        print("---- Workflow started ----")
        for chunk in workflow.stream(inputs, config, stream_mode="values"):
            
            print(f"Streaming chunks{chunk}")

        snapshot = workflow.get_state(config)
        print(f"snapshot at the end of workflow execution {snapshot}")
        if not snapshot.interrupts:
            print("Workflow Finished")
            break
            
        print("!!!! Graph Interrupted !!!!")
        print(f"at node {snapshot.next}")
        interrupt_message = snapshot.tasks[0].interrupts[0].value
        print(f"Interrup message : {interrupt_message}")
        user_input = input("Your Input Required : >")

        inputs =  Command(resume=user_input) 
            