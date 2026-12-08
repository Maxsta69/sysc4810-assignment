from datetime import datetime, time

# sample users from the document
users = {
    "Sasha Kim": "Client",
    "Emery Blake": "Client",
    "Noor Abbasi": "Premium Client",
    "Zuei Adebayo": "Premium Client",
    "Mikael Chen": "Financial Advisor",
    "Jordan Riley": "Financial Advisor",
    "Ellis Nakamura": "Financial Planner",
    "Harper Diaz": "Financial Planner",
    "Alex Hayes": "Teller",
    "Adair Patel": "Teller"
}

# Role inheritance
role_hierarchy = {
    "Client": [],
    "Premium Client": ["Client"],
    "Employee": [],
    "Financial Advisor": ["Employee"],
    "Financial Planner": ["Employee"],
    "Teller": ["Employee"]
}

# Permissions assigned to each role
role_permissions = {
    "Client": {
        "VIEW_OWN_BALANCE",
        "VIEW_OWN_PORTFOLIO",
        "VIEW_ADVISOR"
    },

    "Premium Client": {
        "MODIFY_OWN_PORTFOLIO",
        "VIEW_PLANNER"
    },

    "Employee": {
        "VIEW_CLIENT_BALANCE",
        "VIEW_CLIENT_PORTFOLIO"
    },

    "Financial Advisor": {
        "MODIFY_CLIENT_PORTFOLIO",
        "VIEW_PRIVATE_CONSUMER"
    },

    "Financial Planner": {
        "MODIFY_CLIENT_PORTFOLIO",
        "VIEW_MONEY_MARKET",
        "VIEW_PRIVATE_CONSUMER"
    },

    "Teller": set()
}

def get_all_permissions(role):
    """Return permissions inherited by a role."""
    permissions = set(role_permissions.get(role, set()))

    for parent_role in role_hierarchy.get(role, []):
        permissions.update(get_all_permissions(parent_role))

    return permissions

def check_access(username, operation, target_user = None, now = None):
    """
    Check whether a user is authorized to perform an operation.

    target_user identifies whose client record is being accessed.
    now allows business-hour checks to be tested.
    """

    # base case: if user exists
    if username not in users:
        return False

    role = users[username]

    # Teller hours' restriction
    if role == "Teller":
        current_time = (now or datetime.now()).time()
        
        if not (time(9, 0) <= current_time < time(17, 0)):
            return False
    
    permissions = get_all_permissions(role)

    #Cleint accessing their own info
    own_operations = {
        "VIEW_OWN_BALANCE",
        "VIEW_OWN_PORTFOLIO",
        "VIEW_ADVISOR",
        "MODIFY_OWN_PORTFOLIO",
        "VIEW_PLANNER"
    }

    if operation in own_operations:
        return (
            operation in permissions
            and target_user == username
        )

    # Employees accessing client info
    client_operations = {
        "VIEW_CLIENT_BALANCE",
        "VIEW_CLIENT_PORTFOLIO",
        "MODIFY_CLIENT_PORTFOLIO"
    }

    if operation in client_operations:
        return(
            operation in permissions
            and target_user in users
            and users[target_user] in {
                "Client",
                "Premium Client"
            }
        )

    # viewing investment instruments
    instrument_operations = {
        "VIEW_MONEY_MARKET",
        "VIEW_PRIVATE_CONSUMER"
    }

    if operation in instrument_operations:
        return operation in permissions
    
    # Deny any undefined operation
    return False

def get_available_operations(username, now = None):
    """Return the operations available to a user."""

    if username not in users:
        return []

    operations = {
        "VIEW_OWN_BALANCE",
        "VIEW_OWN_PORTFOLIO",
        "VIEW_ADVISOR",
        "MODIFY_OWN_PORTFOLIO",
        "VIEW_PLANNER",
        "VIEW_CLIENT_BALANCE",
        "VIEW_CLIENT_PORTFOLIO",
        "MODIFY_CLIENT_PORTFOLIO",
        "VIEW_MONEY_MARKET",
        "VIEW_PRIVATE_CONSUMER"
    }

    role = users[username]

    # Client-specific operations
    if role in {"Client", "Premium Client"}:
        return [
            op for op in operations
            if check_access(username, op, username, now)
        ]

    # Employee operations
    if role in {
        "Financial Advisor",
        "Financial Planner",
        "Teller"
    }:
        available = []

        for op in operations:
            if op in {
                "VIEW_CLIENT_BALANCE",
                "VIEW_CLIENT_PORTFOLIO",
                "MODIFY_CLIENT_PORTFOLIO"
            }:
                # Use an existing client as the test target
                target = "Sasha Kim"
            else:
                target = None
            
            if check_access(username, op, target, now):
                available.append(op)

        return available

    return []

