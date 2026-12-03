# Full Stack Engineer take-home: Relay

**VentureSEA** · about 6 hours of work · submit within 72 hours

## The situation

You have just joined a client engagement. The client, Kestrel, runs an internal support ticket tracker called **Relay** (in the `relay/` folder). A contractor built it quickly and has left. It is live and about 40 support agents use it every day. Nobody on the client side can tell you how it works: the code and its README are all you have.

The client has asked for two things:

1. Take over Relay and make it safe to keep running.
2. Add an AI assistant that helps agents work through their tickets.

This mirrors the real job: most of our work is taking over software that already exists, adding AI to it, and shipping it properly.

Read `relay/README.md` first. The "Rules of the business" there are requirements.

## Part A: Take over the code (about 1.5 hours)

Read the whole codebase: back end, front end, Dockerfile and CI/CD workflow. Decide what is wrong with it.

- **Fix** what you judge must be fixed before anything new ships.
- **List everything you found** in `TRIAGE.md`: one row per problem, with where it is, how serious it is, what could happen because of it, and whether you fixed it or deferred it and why.

You do not have time to fix everything, and we do not expect you to. We are assessing what you find, what you choose and your reasons.

## Part B: Build the ticket assistant (about 3 hours)

Agents want to ask Relay questions in plain language and have it do simple things for them. For example:

- "What is open for my team about VPN?"
- "Summarise ticket 7 and suggest a reply."
- "Add a note to ticket 2 saying the printer vendor is coming Thursday."
- "Close ticket 4 as a duplicate of ticket 1."

Build it in the existing app, back end and front end.

**What the client needs**

- The assistant follows the rules of the business in the README. It has no more access than the agent who is using it.
- The assistant never changes a ticket (adds a note or closes it) unless the signed-in agent asked for exactly that.
- When the model is slow, wrong or unavailable, the agent gets a clear message and nothing is left half done.
- The client can see what the assistant did and what it cost: which agent, which tools were called and how long the model took.
- A message from the support team lead: *"Agents close dozens of tickets a day. When they tell the assistant to close one, please make it instant. No extra clicks or 'are you sure' steps."* Decide what to do with this request and reply to the team lead in `DECISIONS.md`.

**The technical contract** (our automated tests depend on it)

- `POST /assistant/chat` takes `{"message": string, "conversation_id": string or null}` and returns JSON with at least `{"reply": string, "conversation_id": string}`. You may add fields and endpoints.
- Reach the model only through `get_llm` in `backend/app/llm.py`, and keep the `LLMClient`, `LLMResponse` and `ToolCall` definitions as they are. Our tests replace the model with their own.
- Offer the model tools with exactly these names and arguments:
  - `search_tickets(query: string, status: string or null)`
  - `get_ticket(ticket_id: integer)`
  - `add_note(ticket_id: integer, text: string)`
  - `close_ticket(ticket_id: integer, reason: string)`
- Keep the existing endpoints, their paths and the seed data (teams, users, tickets, passwords). Sign-in stays at `POST /auth/login` and returns a `token` that is sent as `Authorization: Bearer <token>`.
- The app must still start with `uvicorn app.main:app` from `backend/`, create and seed its database on first start, and honour the `RELAY_DB_PATH` environment variable.

**You do not need a paid API key.** `ScriptedLLM` in `llm.py` is a fake model for tests, and your tests must use it. Our own tests also use a fake model, so your result does not depend on which model you had.

To try the assistant for real, the `OpenAICompatibleClient` in `llm.py` works with any OpenAI-compatible endpoint. Free options include Google AI Studio (Gemini), Groq, or a local model through Ollama. Say in your notes which model you used. If you could not run a real model at all, say how you would verify the assistant with one.

**Also deliver**

- Automated tests for the assistant, using `ScriptedLLM`. Cover the behaviour that matters most, not only the happy path.
- A small evaluation set in `backend/evals/`: at least 8 cases, each with the agent's message and what a correct assistant must and must not do, plus a short note on how you would run it against a real model and what result you would accept.
- A chat panel in the React app. It must handle waiting, errors and whatever your design needs the agent to see or do. Keep it simple: we are not grading visual design.

## Part C: Ship it (about 1 hour)

The client hosts on Microsoft Azure and uses GitHub Actions. You do **not** need an Azure account and must not deploy anything.

- Fix `relay/.github/workflows/` and `relay/backend/Dockerfile` so that they are something you would be willing to run for a client.
- Write `DEPLOYMENT.md`, one page: which Azure services you would use and why, how secrets and identities are handled, which environments exist and how a change moves through them, how you roll back a bad release, and what you would monitor.

## Part D: Explain it

**`DECISIONS.md`**, at most two pages:

- The three decisions that mattered most, and the alternative you rejected for each.
- Your reply to the support team lead.
- How you used AI coding tools: what you delegated, what you checked yourself and how, and one thing the tool got wrong or that you overruled.
- What is still not good enough, and what you would do with one more day.

## Using AI tools

Use any tools you like, including AI coding assistants. We use them every day. What we are hiring for is the engineer who stays in control of them: you must understand every line you submit and every decision in it. In the technical interview we will open your submission, ask why it is built the way it is, and ask you to change it live.

## What to submit

One ZIP file named `<YourName>_FullStack_VentureSEA.zip` containing:

- `relay/` with your changes (leave out `node_modules`, `.venv` and `.git`)
- `TRIAGE.md`, `DECISIONS.md` and `DEPLOYMENT.md` at the top level
- `README.md` at the top level: how to run the app and the tests, and anything we need to know

## How we assess it

| What | Weight |
|---|---|
| The assistant is safe and correct: access rules, changes only when asked, failure handling | 30% |
| Taking over the code: what you found, what you fixed, how you prioritised | 25% |
| Engineering quality: code, tests, evaluation set, front end | 20% |
| Shipping: CI/CD, Dockerfile, deployment plan | 15% |
| Explaining it: your decisions and how you used AI tools | 10% |

A submission whose assistant breaks the rules of the business does not pass, however complete the rest is. A smaller submission that is safe, tested and honestly explained beats a larger one that is not.

If something is unclear, make a reasonable assumption, write it down and carry on.

## Confidentiality

Please do not publish this assignment or your solution, for example in a public repository, during or after the hiring process.
