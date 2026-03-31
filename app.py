"""CLI interface for GeniVerse AI."""

from __future__ import annotations

import textwrap
from pathlib import Path

from core import MultiTaskGenerativeAISystem, validate_environment


class MultiTaskCLI:
    """Simple terminal interface built on top of the shared AI backend."""

    def __init__(self) -> None:
        self.ai_system = MultiTaskGenerativeAISystem()

    def _format_title(self, title: str) -> str:
        """Return a clean output heading."""
        line = "=" * len(title)
        return f"\n{title}\n{line}"

    def _is_file_path(self, value: str) -> bool:
        """Check whether the user likely provided a file path."""
        path = Path(value.strip().strip('"'))
        return path.exists() and path.is_file()

    def _load_text_from_path(self, path_text: str) -> str:
        """Read UTF-8 text from a document path."""
        path = Path(path_text.strip().strip('"'))
        return path.read_text(encoding="utf-8")

    def _collect_multiline_input(self, prompt: str) -> str:
        """Read multi-line input until the user types END on a new line."""
        print(prompt)
        print("Type or paste your content below. Enter 'END' on a new line when finished.")
        lines: list[str] = []
        while True:
            line = input()
            if line.strip().upper() == "END":
                break
            lines.append(line)
        return "\n".join(lines).strip()

    def _get_text_input(self) -> str:
        """Collect source text either from direct input or a file path."""
        raw_input_text = self._collect_multiline_input(
            "\nEnter text to process, or paste a document file path as the first line."
        )
        if not raw_input_text:
            raise ValueError("No input was provided.")

        first_line = raw_input_text.splitlines()[0].strip()
        if len(raw_input_text.splitlines()) == 1 and self._is_file_path(first_line):
            return self._load_text_from_path(first_line)

        return raw_input_text

    def _get_topic_input(self) -> str:
        """Ask the user for a study topic."""
        topic = self._collect_multiline_input("\nEnter a topic for the study plan.")
        if not topic:
            raise ValueError("No topic was provided.")
        return topic

    def _print_wrapped(self, content: str, width: int = 100) -> None:
        """Print output cleanly in the terminal."""
        for paragraph in content.split("\n"):
            if not paragraph.strip():
                print()
                continue
            if paragraph.lstrip().startswith(("-", "*", "1.", "2.", "3.", "4.", "5.")):
                print(paragraph)
            else:
                print(textwrap.fill(paragraph, width=width))

    def _show_menu(self) -> None:
        """Display the main menu."""
        print("\nGeniVerse AI")
        print("--------------------------------")
        print("1. Summarize Text")
        print("2. Ask Questions")
        print("3. Generate Quiz")
        print("4. Create Study Plan")
        print("5. Exit")

    def _handle_summarization(self) -> None:
        """Handle the summarize-text flow."""
        text = self._get_text_input()
        result = self.ai_system.summarize_text(text)
        print(self._format_title("Summary"))
        self._print_wrapped(result)

    def _handle_question_answering(self) -> None:
        """Handle the question-answering flow."""
        context = self._get_text_input()
        question = input("\nEnter your question: ").strip()
        if not question:
            raise ValueError("Question cannot be empty.")
        result = self.ai_system.answer_question(context, question)
        print(self._format_title("Answer"))
        self._print_wrapped(result)

    def _handle_quiz_generation(self) -> None:
        """Handle the quiz-generation flow."""
        text = self._get_text_input()
        result = self.ai_system.generate_quiz(text)
        print(self._format_title("Quiz"))
        self._print_wrapped(result)

    def _handle_study_plan(self) -> None:
        """Handle the study-plan flow."""
        topic = self._get_topic_input()
        result = self.ai_system.create_study_plan(topic)
        print(self._format_title("Study Plan"))
        self._print_wrapped(result)

    def run(self) -> None:
        """Run the interactive CLI application."""
        handlers = {
            "1": self._handle_summarization,
            "2": self._handle_question_answering,
            "3": self._handle_quiz_generation,
            "4": self._handle_study_plan,
        }

        while True:
            self._show_menu()
            choice = input("\nChoose an option (1-5): ").strip()

            if choice == "5":
                print("\nExiting the application. Goodbye!")
                break

            handler = handlers.get(choice)
            if not handler:
                print("\nInvalid choice. Please enter a number from 1 to 5.")
                continue

            try:
                handler()
            except FileNotFoundError:
                print("\nThe file path could not be found. Please try again.")
            except UnicodeDecodeError:
                print("\nThe file could not be read as UTF-8 text. Please provide a plain text file.")
            except ValueError as error:
                print(f"\nInput error: {error}")
            except KeyboardInterrupt:
                print("\nOperation cancelled. Returning to the menu.")
            except Exception as error:
                print(f"\nAn unexpected error occurred: {error}")


def main() -> None:
    """Application entry point."""
    validate_environment()
    MultiTaskCLI().run()


if __name__ == "__main__":
    main()
