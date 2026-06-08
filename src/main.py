from __future__ import annotations

import argparse

from langchain_core.messages import HumanMessage

from src.agent.graph import build_agent


def run_once(question: str) -> str:
    agent = build_agent()
    result = agent.invoke({"messages": [HumanMessage(content=question)]})
    return result["messages"][-1].content


def run_chat() -> None:
    agent = build_agent()
    print("DB 분석 Agent (종료: exit)")
    print("-" * 40)

    while True:
        question = input("\n질문> ").strip()
        if not question:
            continue
        if question.lower() in {"exit", "quit", "q"}:
            break

        result = agent.invoke({"messages": [HumanMessage(content=question)]})
        print("\n답변>")
        print(result["messages"][-1].content)


def main() -> None:
    parser = argparse.ArgumentParser(description="DB 분석 LangGraph Agent")
    parser.add_argument("question", nargs="?", help="단일 질문 실행")
    parser.add_argument("--chat", action="store_true", help="대화형 모드")
    args = parser.parse_args()

    if args.chat:
        run_chat()
        return

    if args.question:
        print(run_once(args.question))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
