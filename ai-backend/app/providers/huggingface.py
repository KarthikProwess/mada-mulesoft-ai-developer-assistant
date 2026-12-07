
import json

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class HuggingFaceProvider:

    MODELS = [
        "deepseek-ai/DeepSeek-V3-0324",
        "meta-llama/Llama-3.1-8B-Instruct"
    ]

    API_URL = (
        "https://router.huggingface.co/v1/chat/completions"
    )

    DEFAULT_MAX_OUTPUT_TOKENS = 2048

    def __init__(self, api_key=None):
        self.api_key = api_key

    def list_models(self):
        return self.MODELS

    def test_connection(self):
        if not self.api_key:
            raise RuntimeError(
                "Hugging Face token is missing."
            )

        return True

    def generate_response(
        self,
        messages,
        model,
        max_output_tokens=None
    ):

        if not self.api_key:
            raise RuntimeError(
                "Hugging Face token is missing."
            )

        if model not in self.MODELS:
            raise RuntimeError(
                "Unsupported Hugging Face model."
            )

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
            "max_tokens": output_limit,
            "temperature": 0.2
        }

        request = Request(
            self.API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json"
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
                    "Hugging Face returned no response."
                )

            choice = choices[0]

            if choice.get("finish_reason") == "length":
                raise RuntimeError(
                    "Hugging Face response was truncated because it "
                    "reached the output token limit. Increase the limit "
                    "or simplify the requirement."
                )

            answer = (
                choice
                .get("message", {})
                .get("content", "")
            )

            if isinstance(answer, list):
                answer = "\n".join(
                    item.get("text", "")
                    for item in answer
                    if isinstance(item, dict)
                    and isinstance(item.get("text"), str)
                )

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError(
                    "Hugging Face returned an empty response."
                )

            return answer.strip()

        except HTTPError as error:

            try:
                error_body = error.read().decode(
                    "utf-8",
                    errors="replace"
                )

                details = json.loads(error_body)

                error_value = details.get("error", {})

                if isinstance(error_value, dict):
                    message = error_value.get(
                        "message",
                        "Unknown API error."
                    )
                else:
                    message = str(error_value)

            except Exception:
                message = "Unable to read API error details."

            raise RuntimeError(
                f"Hugging Face API error "
                f"({error.code}): {message[:1000]}"
            ) from None

        except URLError:
            raise RuntimeError(
                "Could not connect to Hugging Face. "
                "Check your network connection."
            ) from None

        except TimeoutError:
            raise RuntimeError(
                "Hugging Face request timed out."
            ) from None

        except json.JSONDecodeError:
            raise RuntimeError(
                "Hugging Face returned an invalid JSON response."
            ) from None
