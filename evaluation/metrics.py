
from contextlib import contextmanager
from contextvars import ContextVar
from threading import Lock
from time import perf_counter

from langchain_core.callbacks import BaseCallbackHandler


class MetricTracker(BaseCallbackHandler):

    def __init__(self):

        super().__init__()

        self.input_tokens = 0
        self.output_tokens = 0

        self.llm_calls = 0

        self.calls_with_usage = 0

        self.failed_calls = 0

        self.elapsed_seconds = 0

        self._run_ids = set()

        self._lock = Lock()

    def on_chat_model_start(
        self,
        serialized,
        messages,
        *,
        run_id,
        **kwargs
    ):

        with self._lock:

            if run_id not in self._run_ids:

                self._run_ids.add(run_id)

                self.llm_calls += 1

    def on_llm_end(
        self,
        response,
        *,
        run_id,
        **kwargs
    ):

        with self._lock:

            if run_id not in self._run_ids:
                return

            self._run_ids.remove(run_id)

            try:

                message = response.generations[0][0].message

                usage = message.usage_metadata or {}

                if (
                    "input_tokens" in usage
                    and "output_tokens" in usage
                ):

                    self.input_tokens += usage["input_tokens"]

                    self.output_tokens += usage["output_tokens"]

                    self.calls_with_usage += 1

                else:

                    raw = (
                        response.llm_output or {}
                    ).get("token_usage", {})

                    if (
                        "prompt_tokens" in raw
                        and "completion_tokens" in raw
                    ):

                        self.input_tokens += raw["prompt_tokens"]

                        self.output_tokens += raw["completion_tokens"]

                        self.calls_with_usage += 1

            except (AttributeError, IndexError, TypeError):

                pass

    def on_llm_error(
        self,
        error,
        *,
        run_id,
        **kwargs
    ):

        with self._lock:

            if run_id in self._run_ids:

                self._run_ids.remove(run_id)

                self.failed_calls += 1

    def summary(self):

        return {
            "duration_seconds": round(
                self.elapsed_seconds, 4
            ),

            "llm_calls": self.llm_calls,

            "failed_calls": self.failed_calls,

            "calls_with_usage": self.calls_with_usage,

            "input_tokens": self.input_tokens,

            "output_tokens": self.output_tokens,

            "total_tokens": (
                self.input_tokens
                + self.output_tokens
            ),

            "usage_complete": (
                self.calls_with_usage
                == self.llm_calls
            )
        }


ACTIVE_TRACKER = ContextVar(
    "active_tracker",
    default=None
)


@contextmanager
def measure():

    tracker = MetricTracker()

    token = ACTIVE_TRACKER.set(tracker)

    start = perf_counter()

    try:

        yield tracker

    finally:

        tracker.elapsed_seconds = (
            perf_counter() - start
        )

        ACTIVE_TRACKER.reset(token)


def record_groq_start():

    tracker = ACTIVE_TRACKER.get()

    if tracker is not None:

        tracker.llm_calls += 1


def record_groq_failure():

    tracker = ACTIVE_TRACKER.get()

    if tracker is not None:

        tracker.failed_calls += 1


def record_groq_response(response):

    tracker = ACTIVE_TRACKER.get()

    if tracker is None:
        return

    usage = getattr(response, "usage", None)

    if usage is not None:

        tracker.input_tokens += usage.prompt_tokens

        tracker.output_tokens += usage.completion_tokens

        tracker.calls_with_usage += 1
