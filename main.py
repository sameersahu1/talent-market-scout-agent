
from langgraph.types import Command
from graph import graph


def run_scout(role, location):

    initial_state = {
        "role": role,
        "location": location,
        "seniority": "",
        "work_mode": "Any",
        "currency": "INR",
        "clarification_answers": {},
        "clarification_complete": False,
        "postings": [],
        "search_attempts": 0,
        "target_postings": 20,
        "errors": [],
        "assumptions": [],
        "run_notes": []
    }

    config = {
        "configurable": {
            "thread_id": "talent-scout-demo-001"
        }
    }

    result = graph.invoke(
        initial_state,
        config=config
    )

    while "__interrupt__" in result:

        for item in result["__interrupt__"]:
            print("\nAgent needs clarification:")
            print(item.value)

        role_answer = input(
            "\nEnter the specific job role: "
        )

        location_answer = input(
            "Enter the specific location: "
        )

        answers = {
            "role": role_answer,
            "location": location_answer
        }

        result = graph.invoke(
            Command(resume=answers),
            config=config
        )

    print("\n========== MARKET REPORT ==========")

    print(result.get("brief_markdown", ""))

    return result


if __name__ == "__main__":

    print("TALENT MARKET SCOUT AGENT")

    role = input("Enter job role: ")
    location = input("Enter location: ")

    run_scout(role, location)


