"""
Input Validator

Validates user chat requests.
"""

from typing import Optional


class InputValidator:

    MAX_MESSAGE_LENGTH = 4000

    @staticmethod
    def validate(message: Optional[str]) -> str:
        """
        Validate and clean user input.
        """

        if message is None:
            raise ValueError("Message cannot be None.")

        # Remove leading/trailing whitespace
        message = message.strip()

        if not message:
            raise ValueError("Message cannot be empty.")

        if len(message) > InputValidator.MAX_MESSAGE_LENGTH:
            raise ValueError(
                f"Message exceeds {InputValidator.MAX_MESSAGE_LENGTH} characters."
            )

        return message