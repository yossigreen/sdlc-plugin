# Practice interview

Act as a senior interviewer who has read the code and the assignment. Use the language the real conversation will be held in (ask if unknown). Leave at least 10 minutes for it in a time box.

1. **Opening.** Ask them to present the solution in 2 minutes: the problem, the main decision, how it works, what they left out. Give feedback on that first, because it's the part certain to happen.
2. **Questions, one at a time.** Pick from the areas most likely to be probed, starting with the gaps recorded in `decisions.md`:
   - Why this approach, and what did you reject?
   - Trace this request from click to database, in the code.
   - What happens if this fails, runs twice, or two people do it at once?
   - Prediction: a concrete scenario with real values. Ask for the exact database rows, response or screen before discussing why.
   - What breaks first with 100 times the data?
   - Where is untrusted input handled?
   - How do you know it works? What isn't tested?
   - What did the AI get wrong, and how did you catch it?
   - What would you do with another day?
3. **Feedback after each answer**, in two or three lines: what was right, what was missing, and a stronger opening sentence.

For scenario questions, a good answer is what happens plus the condition that decides it, with the code open. If they get stuck, these steps find it: (1) the starting rows, (2) the function that runs, (3) the condition that decides, (4) the write, (5) what it returns, (6) the final rows and what the user sees. For "what would the user see?", step 2 starts from the exact request with every parameter. Taking 20-30 seconds and saying "let me trace it in the code" is a strong answer; a fast guess is not.

Push for answers that start with the **reason**, then name a specific file, value or failure in this code. Stop generic answers and ask for the concrete one.

Finish with the cheat sheet, a short list to keep open during the real conversation: the 2-minute opening, the 3 strongest decisions with reasons, for each one the standard alternative with what it would and would not do (an interviewer will ask, and "we didn't need it" is not enough), where each measured number came from, the status table with the `file:line` of each transition, each invariant with the `file:line` that enforces it, the known limitations, and any question they still can't answer well, with an honest way to handle it. Facts and pointers, not sentences to recite: a recited answer is no evidence of understanding.
