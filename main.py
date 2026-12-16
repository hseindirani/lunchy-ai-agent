from agent.orchestrator import AgentOrchestrator


def main():

    agent = AgentOrchestrator()

    print("Welcome to Lunchy AI!")
    print("Type 'exit' to quit or 'reset' to start a new conversation.")

    while True:

        user_input = input("\nYou: ").strip()

        if not user_input:
            continue

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if user_input.lower() == "reset":
            agent.reset_conversation()
            print("Conversation reset.")
            continue

        response = agent.run(user_input)

        print("Lunchy AI:", response)


if __name__ == "__main__":
    main()