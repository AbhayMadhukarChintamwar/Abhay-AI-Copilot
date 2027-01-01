from backend.Build_prompt.Extractive_llm import llm
from backend.Build_prompt.Answer_question import answer_question
from backend.Retriever.TF_IDF_retriever import retriver

if __name__ == "__main__":

    test_questions = [
        "I have an issue with my payment",
        "My payment failed",
        "Money deducted but order not placed",
        "My payment is still pending",
        "I was charged twice",
        "My refund has not arrived",
        "How do I reset my password?",
        "How can I track my order?",
        "Who won the cricket match?",
    ]

    print("\n" + "=" * 65)
    print("GROUNDED CUSTOMER SUPPORT COPILOT")
    print("=" * 65)

    for question in test_questions:

        print("\nQUESTION:")
        print(question)

        result = answer_question(
            question=question,
            retriever=retriver,
            llm=llm,
            k=10,
            min_score=0.10,
            max_answers=3,
        )

        print("\nANSWER:")
        print(result["answer"])

        print("\nCITATIONS:")
        print(result["citations"])

        print("\nCONFIDENCE:")
        print(result["confidence"])

        print("\nESCALATED:")
        print(result["escalated"])

        print("\nRETRIEVED RECORDS:")
        print(result["retrieved_count"])

        print("-" * 65)

    print("\nTESTING COMPLETED")
