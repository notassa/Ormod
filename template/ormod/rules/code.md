# Code rules

Load only when a brief lists this file. Edit it to suit the project.

- **C1. Follow the patterns already in the codebase.** Consistency beats preference. Check: audit
- **C2. Test behaviour a user of the code can observe.** Such tests survive refactoring. Check: audit
- **C3. Reproduce a bug before fixing it, and keep the test.** Otherwise the fix is a guess. Check: audit
- **C4. Add no dependency the brief does not name.** Each one is a lasting cost. Check: audit
- **C5. Remove code your change makes unused.** Dead code misleads the next agent. Check: audit
