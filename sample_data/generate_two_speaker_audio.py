"""
Generate a realistic 1+ minute 2-person meeting audio conversation
between Alex (Project Lead) and Sarah (Senior Backend Engineer).
Uses distinct speech synthesis voices/rates for each speaker.
"""

import subprocess
from pathlib import Path

CONVERSATION = [
    ("Alex", "Hey Sarah, thanks for hopping on this call. We need to finalize the roadmap for the new payment gateway integration and database upgrade."),
    ("Sarah", "Hey Alex! Yes, I went through the requirements yesterday. For the payment gateway, I've already tested the Stripe webhooks in the sandbox environment."),
    ("Alex", "That's great progress! When do you think we can have the end-to-end integration ready for the staging environment?"),
    ("Sarah", "I can finish the Stripe webhook handler and signature verification by this Thursday at 4 PM. But we also need to decide whether we should support PayPal in this sprint or defer it to sprint 5."),
    ("Alex", "Let's make a decision right now: we will defer PayPal to sprint 5 and focus solely on Stripe for this release. That will keep the scope manageable."),
    ("Sarah", "Agreed, that makes complete sense. Regarding the database upgrade, PostgreSQL 16 migration script is ready, but we have an open question: will we require a 15-minute maintenance window during off-peak hours?"),
    ("Alex", "Yes, let's schedule a 15-minute maintenance window on Sunday at 2 AM. Sarah, can you notify the customer support team about the scheduled downtime?"),
    ("Sarah", "Will do, Alex. I will send the maintenance email notification to the support team by Friday noon."),
    ("Alex", "Awesome. Are there any blockers or risks on your radar?"),
    ("Sarah", "One risk: our SSL certificate on the webhook endpoint expires next week. We need DevOps to renew the wildcard certificate before we deploy to production."),
    ("Alex", "Got it. I will assign myself the task to follow up with DevOps to get the SSL certificate renewed by Wednesday."),
    ("Sarah", "Sounds good! I'll get back to coding and update the Jira tickets accordingly."),
    ("Alex", "Thanks Sarah. Let's catch up on Thursday for the final demo. Have a great day!")
]


def generate_two_speaker_audio(output_wav: str = "sample_data/two_speaker_meeting_1min.wav"):
    output_path = Path(output_wav).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Build PowerShell script with alternating voices/pitch
    ps_commands = [
        "Add-Type -AssemblyName System.Speech",
        "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer",
        f"$synth.SetOutputToWaveFile('{str(output_path).replace("'", "''")}')",
        "$voices = $synth.GetInstalledVoices()",
    ]

    for speaker, text in CONVERSATION:
        escaped_text = text.replace('"', '""').replace("'", "''")
        if speaker == "Alex":
            # Voice 1 (Standard / Male if available)
            ps_commands.append(f"""
if ($voices.Count -ge 1) {{ $synth.SelectVoice($voices[0].VoiceInfo.Name) }}
$synth.Rate = 0
$synth.Speak('{speaker}: {escaped_text}')
Start-Sleep -Milliseconds 400
""")
        else:
            # Voice 2 (Alternate / Female if available or slightly higher rate)
            ps_commands.append(f"""
if ($voices.Count -ge 2) {{ $synth.SelectVoice($voices[1].VoiceInfo.Name) }}
else {{ $synth.Rate = 1 }}
$synth.Speak('{speaker}: {escaped_text}')
Start-Sleep -Milliseconds 400
""")

    ps_commands.append("$synth.Dispose()")
    ps_commands.append('Write-Output "GENERATION_DONE"')

    full_ps = "\n".join(ps_commands)
    print("Generating 2-speaker 1+ minute meeting recording...")

    res = subprocess.run(["powershell", "-Command", full_ps], capture_output=True, text=True)
    if "GENERATION_DONE" in res.stdout and output_path.exists():
        size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"Generated 2-speaker audio successfully: {output_path} ({size_mb:.2f} MB)")
        return output_path
    else:
        print("Error generating audio:", res.stderr)
        return None


if __name__ == "__main__":
    generate_two_speaker_audio()
