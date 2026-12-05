import time
from functools import wraps


def timeit(func):
    """A decorator that prints the execution time of the function."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        # Record the start time
        start_time = time.perf_counter()

        # Execute the actual function
        result = func(*args, **kwargs)

        # Record the end time
        end_time = time.perf_counter()

        # Calculate and print the duration
        execution_time = end_time - start_time
        print(f"{execution_time:.4f},")

        # Return the original function's result
        return result

    return wrapper


