# Decisions

## 3 biggest decisions:

1. I decided to fix every critical issue first before implementing the main feature (the LLM assistant). The reason is that if the system breaks easily, it does not matter how good the feature is. Alternative I rejected: build the assistant first and fix the security issues later.

2. I decided to refactor the code to a Controller-Service-Repository (CSR) design pattern. I wanted to separate concerns, so the controller only handles HTTP, the service holds the business logic, and the repository holds the queries. That makes the code easier to read, maintain, and change later. Alternative I rejected: keep the original layout and just patch the bugs, because the same logic would stay mixed in the controllers.

3. I refuse instant close without confirmation. Speed is not safety, and a closed ticket is hard to undo. More importantly, asking the AI to close a ticket without confirmation means the AI can execute actions outside the rules. Alternative I rejected: close the ticket immediately when the agent asks, without a confirmation step.

## Reply to the support team lead:

I understand that agents close many tickets every day and want it to be fast, but closing a ticket is a permanent action. If the assistant makes a mistake, the ticket is already gone. That is why I made the assistant ask for confirmation first. I will keep the confirmation simple: one click to confirm, so it should not slow the agents down much.

## How I used AI:

- I delegated code scaffolding and the design pattern migration to AI, to separate the logic from the controller and move the queries into the repository.
- I checked the work myself by reading every changed file, running the test suite, and testing the login and ticket flows by hand. I also kept the CSR pattern simple (plain functions, no extra classes), because we do not need a heavy pattern for this app.
- One thing I overruled: when the AI made the change too big, I cut it back to the minimum needed. The app should stay easy to understand, especially for the next engineer.

## What is still not good enough, and what I would do with one more day:

- Keep showing the assistant chat history for the logged in user, so the history stays after a page refresh.
- Give the AI assistant an action to display the retrieved ticket in the main section, so the ticket data is not only shown in the chat history.
- With one more day, I would also finish the password hashing migration properly (salted hashing like bcrypt). Right now I switched MD5 to SHA256, but that is not strong enough for a real production system.
