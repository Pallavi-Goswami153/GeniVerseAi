"""
Shared AI logic for the GeniVerse AI project.

This module keeps the LangChain + Gemini workflow separate from the interface
layer, so both CLI and web apps can reuse the same backend.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_text_splitters import RecursiveCharacterTextSplitter


@dataclass
class SimpleConversationMemory:
    """Small fallback memory store for follow-up questions."""

    history: list[dict[str, str]] = field(default_factory=list)

    def load(self) -> str:
        """Return prior Q&A turns as plain text."""
        if not self.history:
            return "No previous conversation."
        return "\n".join(
            f"User: {item['question']}\nAssistant: {item['answer']}" for item in self.history
        )

    def save(self, question: str, answer: str) -> None:
        """Store a completed question-answer pair."""
        self.history.append({"question": question, "answer": answer})

    def clear(self) -> None:
        """Reset the memory."""
        self.history.clear()


def validate_environment() -> None:
    """Ensure the Gemini API key exists before starting the app."""
    load_dotenv()
    if not os.getenv("GOOGLE_API_KEY"):
        raise EnvironmentError(
            "Missing GOOGLE_API_KEY. Add it to your .env file before running the app."
        )


class MultiTaskGenerativeAISystem:
    """Reusable backend service for summarization, QA, quiz, and study plans."""

    def __init__(
        self,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.3,
        chunk_size: int = 3500,
        chunk_overlap: int = 300,
    ) -> None:
        self.model = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
        )
        self.output_parser = StrOutputParser()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        self.memory = SimpleConversationMemory()
        self.prompts = self._build_prompts()

    def update_config(self, model_name: str, temperature: float) -> None:
        """Update model configuration dynamically."""
        self.model = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
        )

    def _build_prompts(self) -> dict[str, PromptTemplate]:
        """Create reusable prompts for each task."""
        return {
            "summarize": PromptTemplate.from_template(
                """
                You are an expert summarization assistant.

                Summarize the following content in a concise, accurate, easy-to-read way.
                Requirements:
                - Start with a short 2-3 sentence overview
                - Then provide bullet points of the most important ideas
                - Keep the tone clear and informative
                - Do not add information that is not in the source

                Content:
                {text}
                """
            ),
            "qa": PromptTemplate.from_template(
                """
                You are a careful question-answering assistant.

                Answer the question using only the context below.
                Requirements:
                - Be accurate and context-based
                - If the answer is not available in the context, clearly say:
                  "The answer is not available in the provided text."
                - Keep the response direct and helpful

                Conversation history:
                {history}

                Context:
                {context}

                Question:
                {question}
                """
            ),
            "quiz": PromptTemplate.from_template(
                """
                You are a quiz generation assistant.

                Create exactly 5 question-and-answer pairs from the content below.
                Requirements:
                - Cover the most important ideas
                - Keep questions clear and educational
                - Format exactly like this:
                  1. Question: ...
                     Answer: ...
                  2. Question: ...
                     Answer: ...
                - Do not invent facts outside the content

                Content:
                {text}
                """
            ),
            "study_plan": PromptTemplate.from_template(
                """
                You are an expert study coach.

                Create a practical step-by-step study plan for the topic below.
                Requirements:
                - Start with a short goal statement
                - Break the plan into weekly or stage-based steps
                - Include key concepts to learn
                - Add practice suggestions
                - End with revision and self-assessment tips
                - Keep it beginner-friendly but actionable

                Topic:
                {topic}
                """
            ),
            "chunk_summary": PromptTemplate.from_template(
                """
                Summarize this chunk into short factual notes.
                Focus only on key ideas, terms, and important details.

                Text:
                {text}
                """
            ),
        }

    def _build_chain(self, prompt: PromptTemplate):
        """Create a simple runnable pipeline."""
        return prompt | self.model | self.output_parser

    def clear_memory(self) -> None:
        """Expose memory reset for UI actions."""
        self.memory.clear()

    def _compress_long_text(self, text: str) -> str:
        """Condense long text into smaller notes before downstream processing."""
        if len(text) <= 100000:
            return text

        chunk_chain = self._build_chain(self.prompts["chunk_summary"])
        chunks = self.text_splitter.split_text(text)
        condensed_notes: list[str] = []

        for index, chunk in enumerate(chunks, start=1):
            summary = chunk_chain.invoke({"text": chunk})
            condensed_notes.append(f"Chunk {index} notes:\n{summary}")

        return "\n\n".join(condensed_notes)

    def summarize_text(self, text: str) -> str:
        """Generate a summary from source text."""
        prepared_text = self._compress_long_text(text)
        return self._build_chain(self.prompts["summarize"]).invoke({"text": prepared_text})

    def answer_question(self, context: str, question: str) -> str:
        """Answer a question using only the provided context."""
        prepared_context = self._compress_long_text(context)
        answer = self._build_chain(self.prompts["qa"]).invoke(
            {
                "history": self.memory.load(),
                "context": prepared_context,
                "question": question,
            }
        )
        self.memory.save(question, answer)
        return answer

    def generate_quiz(self, text: str) -> str:
        """Generate five Q&A pairs from the source text."""
        prepared_text = self._compress_long_text(text)
        return self._build_chain(self.prompts["quiz"]).invoke({"text": prepared_text})

    def create_study_plan(self, topic: str) -> str:
        """Generate a study plan for a topic."""
        return self._build_chain(self.prompts["study_plan"]).invoke({"topic": topic})
