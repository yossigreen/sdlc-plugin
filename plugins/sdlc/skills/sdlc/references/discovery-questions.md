# Discovery questions

For the clarification meeting before the build, and for intake: any question the material doesn't answer goes into the gaps. Business questions go to the person who owns the problem (the interviewer, in a drill), not to your own judgment.

## The business (ask these first)
- What does a real working day look like for the user? What do they open first, and what do they decide?
- What is the most expensive failure we are trying to prevent?
- If I can build only part of it, what must not break?
- Can I see a real example of the input?

## The data
- What identifies the same item across inputs? Is the ID unique globally, or only within its parent?
- Is each input a full snapshot or only the changes? What does it mean when an item is missing?
- Can inputs arrive late or out of order?
- When an item comes back changed, which changes mean someone has to look at it again?
- Can an item move to another owner?
- If part of an input is invalid, do we reject all of it or skip the bad parts?

## The work
- What does the user record on an item: a status, notes, who did it? Can it be undone or reopened?
- Do users start from a list of items, or from their parent?
- How many people use it at once, and can two of them act on the same item?

## Scope
- What are the numbers: users, items, input size?
- What is out of scope, such as sign-in, notifications or export?
- Close with: "In the time I have, I'll build X and leave out Y. Is anything wrong with that?"
