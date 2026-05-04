from multiagent import run_multiagent


def main():
    print("=" * 80)
    print("Research Agent Chatbot")
    print("Type your question and press Enter.")
    print("Type 'exit' or 'quit' to stop.")
    print("=" * 80)
    print("\nExample questions:")
    print("- how are you")
    print("- Who are the authors of 978-3-031-57870-0_4.pdf?")
    print("- Summarize the main contribution of neural network in ebpf xdp.pdf")
    print("- Compare decision tree flow based ids.pdf and neural network in ebpf xdp.pdf")
    print("- latest developments in eBPF security")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() in {"exit", "quit"}:
            print("\nBot: Goodbye!")
            break

        if not question:
            print("\nBot: Please enter a question.")
            continue

        try:
            answer = run_multiagent(
                question=question,
                mode="auto",
                active_pdf=None
            )

            print("\nBot:")
            print(answer)

        except KeyboardInterrupt:
            print("\nBot: Goodbye!")
            break

        except Exception as e:
            print(f"\nBot: Error occurred -> {e}")


if __name__ == "__main__":
    main()