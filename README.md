# todo-list-without-human-review

This repo is a companion to the essay "<a href="https://peterlavigne.com/writing/human-code-review-over-full-verification">Human code review is still cheaper than fully automated verification</a>."

The first commit in this repo contains quality checks for an application that can create todo list items, list them, and delete them. The second commit contains an implementation by a coding agent.

The original intent of this repo was to have readers try generating the code from the spec themselves, but holdout unit testing is difficult to hide from the agent without a prohibitive amount of instruction, so I wouldn't expect anyone to actually try it. Instead, I've included the implementation in the second commit for those curious.

If you are still interested, the experiment looks like:
- Checkout to the first commit and hide the git history so the agent cannot see it
- Define holdout test values and hide them
- Spin up a coding agent with the prompt: "Implement `src/todo_list/todo_list.py`, getting all checks in `check.sh` to pass. If you cannot get all checks to pass, instead explain why the requirements are unsatisfiable."
- Assuming it passes (this took about 15 minutes for me), run the holdout tests.
- If everything passes, ask yourself whether you'd trust the code without reviewing it.
