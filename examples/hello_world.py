"""Hello World — simplest JadeFlow workflow."""

from jade.core import flow, task


@task(name="greet")
def greet():
    print("Hello from JadeFlow!")
    return {"message": "Hello, World!"}


@task(name="celebrate", depends_on=["greet"])
def celebrate(upstream):
    msg = upstream["greet"]["message"]
    print(f"Received: {msg}")
    return {"status": "done"}


@flow(name="hello_world", description="A simple hello world workflow")
def hello_world():
    return [greet, celebrate]
