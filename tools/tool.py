from itertools import count

from langchain.agents import create_agent
from langchain.tools import tool


@tool
def lookup_ticket(ticket_id: str):
    """ Look up ticket for checking status of ticket"""
    print(f"Looking for Ticket ({ticket_id})!r⌕")
    tickets = {"TKT-88": "waiting on customer", "TKT-89": "In Progress"}
    return tickets.get(ticket_id, "Ticket is not found!..👀")

@tool
def lookup_orders(order_id: str):
    """Look up order for checking statud of order"""
    print(f"Looking for {order_id}!r⌕")
    orders = {"ORD-1042": "Shipped", "ORD-1043": "Processing"}
    return orders.get(order_id, "Order is not found!..👀")


def make_flaky_lookup():
    """Create a demo tool with a fresh timeout on its first attempt."""
    attempts = count(1)

    @tool
    def flaky_lookup(ticket_id: str) -> str:
        """Look up the status of a support ticket by ID."""
        attempt = next(attempts)
        print(f"Ticket service attempt {attempt}")
        if attempt == 1:
            raise TimeoutError("Simulated ticket-service timeout")
        return lookup_ticket.invoke({"ticket_id": ticket_id})

    return flaky_lookup
