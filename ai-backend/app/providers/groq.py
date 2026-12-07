
import json

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class GroqProvider:

    MODELS = [
        "openai/gpt-oss-20b"
    ]

    API_URL = "https://api.groq.com/openai/v1/chat/completions"

    DEFAULT_MAX_OUTPUT_TOKENS = 700

    def __init__(self, api_key=None):
        self.api_key = api_key

    def list_models(self):
        return self.MODELS

    def test_connection(self):
        if not self.api_key:
            raise RuntimeError("Groq API key is missing.")

        return True

    def generate_response(
        self,
        messages,
        model,
        max_output_tokens=None
    ):

        if not self.api_key:
            raise RuntimeError("Groq API key is missing.")

        if model not in self.MODELS:
            raise RuntimeError("Unsupported Groq model: " + str(model))

        output_limit = (
            max_output_tokens
            if max_output_tokens is not None
            else self.DEFAULT_MAX_OUTPUT_TOKENS
        )

        if (
            isinstance(output_limit, bool)
            or not isinstance(output_limit, int)
            or output_limit <= 0
        ):
            raise ValueError(
                "max_output_tokens must be a positive integer."
            )

        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": output_limit
        }

        request = Request(
            self.API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "MADA-AI-Assistant/0.1"
            },
            method="POST"
        )

        try:
            with urlopen(request, timeout=120) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

            choices = result.get("choices", [])

            if not choices:
                raise RuntimeError(
                    "Groq returned no response."
                )

            choice = choices[0]

            if choice.get("finish_reason") == "length":
                raise RuntimeError(
                    "Groq response was truncated because it reached "
                    "the output token limit. Increase the limit or "
                    "simplify the requirement."
                )

            answer = (
                choice
                .get("message", {})
                .get("content", "")
            )

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError(
                    "Groq returned an empty response."
                )

            return answer.strip()

        except HTTPError as error:

            try:
                error_body = error.read().decode(
                    "utf-8",
                    errors="replace"
                )

                try:
                    details = json.loads(error_body)
                    error_value = details.get("error", details)

                    if isinstance(error_value, dict):
                        message = error_value.get(
                            "message",
                            "Unknown API error."
                        )
                    else:
                        message = str(error_value)

                except json.JSONDecodeError:
                    message = "Unable to parse API error details."

            except Exception:
                message = "Could not read the API error response."

            raise RuntimeError(
                f"Groq API error ({error.code}): {message[:1000]}"
            ) from None

        except URLError:
            raise RuntimeError(
                "Could not connect to Groq. Check your network connection."
            ) from None

        except TimeoutError:
            raise RuntimeError(
                "Groq request timed out."
            ) from None

        except json.JSONDecodeError:
            raise RuntimeError(
                "Groq returned an invalid JSON response."
            ) from None
