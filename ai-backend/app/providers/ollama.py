
import json
import urllib.request
import urllib.error


class OllamaProvider:

    BASE_URL = "http://localhost:11434"

    # Default generation limit for normal chat.
    MAX_GENERATION_TOKENS = 350

    TEMPERATURE = 0.2
    REQUEST_TIMEOUT = 300

    def __init__(self, base_url=None):
        self.base_url = (
            base_url or self.BASE_URL
        ).rstrip("/")

    def list_models(self):
        url = f"{self.base_url}/api/tags"

        try:
            request = urllib.request.Request(
                url,
                method="GET"
            )

            with urllib.request.urlopen(
                request,
                timeout=10
            ) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

            models = result.get("models", [])

            return [
                model.get("name")
                for model in models
                if isinstance(model, dict) and model.get("name")
            ]

        except Exception:
            raise RuntimeError(
                "Could not retrieve Ollama models. "
                "Check whether Ollama is running."
            ) from None

    def generate_response(
        self,
        messages,
        model,
        max_output_tokens=None
    ):
        if not isinstance(model, str) or not model.strip():
            raise ValueError(
                "A valid Ollama model name is required."
            )

        output_limit = (
            max_output_tokens
            if max_output_tokens is not None
            else self.MAX_GENERATION_TOKENS
        )

        if (
            isinstance(output_limit, bool)
            or not isinstance(output_limit, int)
            or output_limit <= 0
        ):
            raise ValueError(
                "max_output_tokens must be a positive integer."
            )

        url = f"{self.base_url}/api/chat"

        body = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "num_predict": output_limit,
                "temperature": self.TEMPERATURE
            }
        }

        data = json.dumps(body).encode("utf-8")

        request = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.REQUEST_TIMEOUT
            ) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

            if result.get("done_reason") == "length":
                raise RuntimeError(
                    "Ollama response was truncated because it reached "
                    "the output token limit. Increase the limit or "
                    "simplify the requirement."
                )

            answer = result.get(
                "message", {}
            ).get("content", "")

            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            return answer.strip()

        except urllib.error.HTTPError as error:
            raise RuntimeError(
                f"Ollama API error ({error.code}). "
                "Check the model name and Ollama configuration."
            ) from None

        except urllib.error.URLError:
            raise RuntimeError(
                "Could not connect to Ollama. "
                "Make sure Ollama is running at " + self.base_url
            ) from None

        except TimeoutError:
            raise RuntimeError(
                "Ollama request timed out after "
                f"{self.REQUEST_TIMEOUT} seconds."
            ) from None

        except json.JSONDecodeError:
            raise RuntimeError(
                "Ollama returned an invalid JSON response."
            ) from None

    def test_connection(self):
        try:
            self.list_models()
            return True

        except Exception:
            return False
