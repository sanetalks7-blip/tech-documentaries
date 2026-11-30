# Tech Documentaries — one-time setup

Open the Claude app → Code tab → choose the `tech-documentaries` folder, then paste:

    Set up this tech documentary workspace:
    1. Create .claude/skills/tech-doc-maker/ and copy skill/SKILL.md into it.
    2. Copy tools/env.example to tools/.env and ask me for each key one by one
       (Serper, Pexels, Pixabay, my contact email for Wikimedia). Don't print the keys back.
    3. Install the Python packages: python3 -m pip install --user -r tools/requirements.txt (no Homebrew, Intel Mac)
    4. Run: python3 tools/tech_media_finder.py check   and   python3 tools/parallax.py --help
    5. Tell me in simple words what works and what's missing.

Then for a video: make a folder `videos/<name>/` with script.txt and voiceover.mp3 and say
"Make a tech documentary for videos/<name> using the tech-doc-maker skill."
