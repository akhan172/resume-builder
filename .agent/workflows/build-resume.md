---
description: Tailor resume.json from profile.json using a Job Description and compile it to PDF
---

# Resume Builder Workflow

When the user triggers `/build-resume` and provides a Job Description (JD):

1. **Read Context Files:**
   - Read `profile.json` to get the candidate's complete experience, skills, and projects.
   - Read `prompts\resume-prompt.md` for the strict tailoring, keyword optimization, and formatting rules.

2. **Generate Tailored JSON:**
   - Analyze the provided JD against `profile.json` following every rule in `prompts\resume-prompt.md`.
   - Ensure the output strictly matches the exact JSON schema expected by `generate_pdf.py` (no missing keys, no extra markdown text).
   - Write the resulting valid JSON to `output/resume.json` (or a timestamped filename like `output/resume_<company>.json`).

3. **Compile to PDF:**
   - Run the terminal command:
     ```bash
     python generate_pdf.py output/resume.json output/resume.pdf
     ```
   - Verify that `output/resume.pdf` was created without Python errors or layout overflow warnings.

4. **Finish:**
   - Report the key JD keywords matched and provide a direct link/path to `output/resume.pdf`.