---
name: profile
description: Interview a job seeker, learn their voice with consent, prepare a personal CV and optimise LinkedIn.
---

# Personal job search

Use the project virtual environment's Python for all commands. For LinkedIn alone go straight to the optional review.

Use when the owner asks to set up Jobs or resume the interview. Run `python core/run.py profile start` from the project root. It creates missing private files and preserves edits. Always check `profile status` to resume. Never overwrite an existing profile with a template.

## Interview
Ask one or two related questions at a time, skip what the person already answered, and let them pause. Start with “What would you like to be doing in your next job, and what would make an offer worth taking?” They can be unsure. Offer to work through a real job they choose. No example roles, inherited answers or automatic applications.

Use the existing headings in data/files/jobs. Replace each [ask] only after checking your interpretation with the owner. Record an explicit preference to skip as “Ask me when relevant” or “Leave blank”. Never turn a skipped question into a factual answer.

1. **search.md** • Ask about roles, work they enjoy, cities, commuting, remote work, start date, minimum pay, contract security and exclusions. Agree whether searching, drafting, reminders and browser use are wanted separately. Default to preparing local drafts only.
2. **answers.md** • Ask which CV or LinkedIn export they want to share. If none, interview them about recent work, projects and education. Confirm their preferred name and reachable address. Ask about eligibility and sponsorship only as needed. Record evidence for each claim, including what they personally did, dates and numbers. Mark uncertain claims and questions that need an answer every time. Never ask for passwords, identity documents or financial account data.
3. **voice.md** • Ask for two or three short messages they wrote willingly, ideally a professional note and a casual one. Names may be removed. If none, ask how they would explain their work aloud. Compare wording, formality, length, punctuation, greetings and how they ask for help. Propose two short drafts in different registers using only confirmed facts. Ask which phrases they would change. Save the approved wording and patterns, including words to avoid. Keep raw examples out of the profile by default. If they decline, offer plain wording and review every time.
4. **resume.md** • Build a factual master CV in the owner's language. Use NAME: and CONTACT: on separate lines. Use ## for sections, @ employer | place, = role | dates, - for bullets and * label: value for skills. Read it back and correct anything overstated. Do not invent a qualification or number. Confirm their boundaries before using it.
5. Summarise target roles, constraints, evidence, voice and open decisions. Ask for corrections. The file check measures completeness only. Run `python core/run.py profile status` and report what remains.

## First real role
Use the Jobs skill. Record only a role the owner picked or a verified posting within an agreed search. State requirements, evidence, gaps, compensation and location. Explain ranking. When revising an existing profile, keep changes local. Never publish personal material or send messages as part of setup.

## Optional LinkedIn review
Ask whether the owner wants a review. They can supply a profile export, paste specific sections or authorise a read of their own visible profile. Verify identity first. Never request credentials. If access is unavailable, label the source and avoid claiming a live check.

Run `python core/run.py profile linkedin`. Use the private worksheet and keep the original text separate from proposals.

1. Ask which roles and locations to prioritise. Pick actual listings with the owner. Compare recurring requirements to the CV and approved evidence. Flag gaps and contradictions, including end dates, study status and relocation.
2. Compare headline, About, experience, education, skills, projects, Featured and job preferences. Distinguish missing from unseen. Preserve strong evidence. Verify that every public link works for a signed-out visitor and that the described capability is actually available.
3. Draft a short headline and a natural About opening in the owner's approved voice. Suggest only evidenced achievements and skills. Show the current wording, reason and proposed change together. Do not invent numbers, keywords or enthusiasm.
4. Offer a separate outreach pass. With permission, check actual roles and relationship history. Keep drafts, pending invitations, sent messages, replies, introductions and interviews distinct. Prepare a specific question the recipient can answer.
5. Save private drafts and ask which edits the owner wants. Neither setup nor profile review authorises a post, edit, connection request or message. After any separately authorised update, reopen the visible profile and verify each change.
