from Phase1.state import state

def email_extractore(state: state):
    email = state["email_input"]
    
    email_to = email["to"]
    email_from = email["from"]
    email_subject = email["subject"]
    email_body = email["body"]
    return [email_to, email_from, email_subject, email_body]