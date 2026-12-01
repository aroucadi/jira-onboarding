# assets/demo.tape — 18-second Jira Onboarding Demo
Output assets/demo.gif
Output assets/demo.mp4

Set Shell "bash"
Set FontSize 16
Set Width 1200
Set Height 680
Set Padding 24
Set Theme "Catppuccin Mocha"
Set TypingSpeed 45ms
Set Framerate 30

Type "# 1. Audit Jira blueprint for broken transitions and forbidden terms"
Enter
Sleep 600ms
Type "python3 scripts/audit_jira_blueprint.py references/jira-architecture-rubric.md"
Enter
Sleep 3500ms

Type "# 2. Generate 10-slide executive Jira Cadrage PowerPoint deck"
Enter
Sleep 600ms
Type "python3 scripts/generate_jira_deck.py --output Cadrage_Jira.pptx"
Enter
Sleep 4000ms
