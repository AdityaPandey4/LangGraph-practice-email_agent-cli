from langchain.tools import tool

@tool
def send_email(to: str, subject: str, body: str):
    '''
    This tool can be used to send an email to the user 

    Args:
    to (str): the email address of the recipient
    subject (str): the subject of the email
    body (str): the body of the email   


    
    
    '''
    print(f"Sending email to {to} with subject '{subject}' and body '{body}'")

@tool
def Done():
    '''This tool is used to indicate that the task has been completed and that there are no more tool calls to be made.
    Args:    
    None
    '''
    print("The task has been completed")
    return "Done"