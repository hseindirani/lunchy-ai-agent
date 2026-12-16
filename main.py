from agent.orchestrator import AgentOrchestrator


def main():

    agent = AgentOrchestrator()

    user_input = input("You: ")

    response = agent.run(user_input)

    print("Lunchy AI:", response)


if __name__ == "__main__":
    main()