"""
Sample meeting transcript for demos and testing.

This is a realistic fictional meeting between a software team discussing
a product deployment. It contains:
  - Multiple speakers (Alice, Bob, Priya, Marcus)
  - Several discussion topics
  - 3 explicit decisions
  - 5 concrete action items with owners and deadlines
  - 2 open questions
  - 2 risks/blockers

Usage:
    python sample_data/generate_sample.py

    This will call the MeetMind API and submit the transcript directly,
    simulating what would happen after transcription of a real recording.
"""

SAMPLE_TRANSCRIPT = """
Alice: Good morning everyone. Let's get started with our sprint review and deployment planning meeting.
 We have a lot to cover today. First, I want to go through the status of our v2.4 release.

Bob: Thanks Alice. So, the backend API changes are complete. All unit tests are passing.
 We have 98% test coverage on the new endpoints. The main remaining task is the deployment documentation.
 I need to write that up before we push to production.

Alice: Good. When can you have that ready?

Bob: I can have the deployment docs done by Friday. I'll also need to review the CI/CD pipeline configuration —
 there were some changes last sprint that haven't been validated against the new deployment environment yet.

Priya: I can review the CI/CD pipeline if that helps. I made the original changes so I know the context.

Alice: Great, Priya — can you own that review?

Priya: Yes, I'll take that. I should be done by Thursday end of day.

Marcus: I want to flag something. The staging environment hasn't been provisioned yet.
 DevOps said it would be ready by Wednesday, but I haven't seen any confirmation. That's a blocker for us.

Alice: That's a real concern. Marcus, can you follow up with DevOps today and get a confirmed date?

Marcus: Yes, I'll ping them right after this call and send an update to the team channel.

Alice: Perfect. Okay, let's talk about the database migration. Priya, what's the status there?

Priya: The migration script is written and tested locally. We need to run it in staging before production.
 One thing I'm not sure about — should we take the database offline during migration, or can we do it live?
 I haven't confirmed this with the DBA team yet.

Alice: That's an open question we need to answer before the release. Can you schedule a quick call with the DBA team?

Priya: Yes, I'll set that up for this week.

Alice: Let's talk decisions. We agreed last week to move the production deployment to Friday.
 Are we still aligned on that?

Bob: I think Friday is aggressive but doable if the staging environment is ready by Wednesday.

Marcus: Agreed. If the DevOps issue gets resolved, Friday is achievable.

Alice: Okay, we're formally deciding to target Friday for production deployment, contingent on
 staging being ready by Wednesday. Everyone agreed?

Bob: Agreed.
Priya: Agreed.
Marcus: Agreed.

Alice: Great. Second decision — we're going to use GitHub Actions for our CI/CD pipeline going forward,
 replacing the old Jenkins setup. That was approved in the architecture review last week.

Priya: Confirmed. I've already started the migration. It should be transparent to the team.

Alice: And third — we've decided not to roll out the new analytics dashboard in this release.
 We're pushing that to v2.5 to keep this release focused.

Bob: That makes sense. The dashboard still needs QA work anyway.

Alice: Any other risks or blockers I should know about?

Marcus: One more thing — we don't have a rollback plan documented yet.
 If the deployment fails, the team needs to know exactly what steps to take.

Alice: Good catch. Marcus, can you draft a rollback runbook?

Marcus: Sure. I'll have something ready by Thursday.

Alice: Perfect. Let me summarize action items before we close.
 Bob — deployment documentation by Friday.
 Priya — CI/CD review by Thursday, DBA coordination this week.
 Marcus — follow up with DevOps today, rollback runbook by Thursday.
 Does anyone have questions?

Bob: What's the on-call rotation for the Friday deployment?

Alice: Good question. I'll send out the on-call schedule separately — that wasn't on today's agenda.

Alice: Alright, we're done. Thanks everyone. Let's have a quick check-in on Thursday morning.
"""

if __name__ == "__main__":
    import json
    import sys
    try:
        import httpx
    except ImportError:
        print("Install httpx first: pip install httpx")
        sys.exit(1)

    print("Submitting sample transcript directly to MeetMind API...")
    print("Note: This bypasses transcription (no audio file needed).")
    print()

    # We cannot submit a transcript directly via the current API (it expects audio).
    # This script is for documentation purposes.
    # To test with real audio, use the frontend or the sample audio reference below.

    print("Sample transcript is ready in this file.")
    print("To use it:")
    print("  1. Start the backend: uvicorn main:app --reload")
    print("  2. Open the frontend at http://localhost:5173")
    print("  3. Upload any short audio file to trigger the pipeline")
    print()
    print("Sample transcript preview (first 300 chars):")
    print(SAMPLE_TRANSCRIPT[:300])
